#!/usr/bin/env python3
"""PP-A flight instructor for X-Plane 12 (spoken in Brazilian Portuguese).

Speaks over X-Plane with an offline neural voice (Piper) while the sim stays in en-US.
Reads sim data over the local network (UDP RREF, port 49000); no plugin required.
Spoken content and in-code identifiers are pt-BR by design; see README.md.

Usage:
  python3 instructor.py                 interactive menu
  python3 instructor.py aula c172       narrated ground school
  python3 instructor.py voar c172       in-flight instructor (start X-Plane before or after)
  python3 instructor.py gerar           rewrite the .fms plans (X-Plane Output/FMS plans + resources/)
  python3 instructor.py demo c172       synthetic flight without X-Plane (test)

Aircraft: c172, c172g, sr22, be9l (King Air C90B), c750 (Citation X), evot (Lancair Evolution).
"""
import argparse
import datetime
import json
import math
import os
import queue
import re
import socket
import struct
import subprocess
import sys
import threading
import time

BASE = os.path.dirname(os.path.abspath(__file__))  # <repo>/instructor
REPO = os.path.dirname(BASE)


def _xplane_root():
    """X-Plane folder: $XPLANE_ROOT, or the first parent that contains X-Plane.app."""
    if os.environ.get("XPLANE_ROOT"):
        return os.environ["XPLANE_ROOT"]
    d = REPO
    while d != os.path.dirname(d):
        if os.path.isdir(os.path.join(d, "X-Plane.app")) or os.path.isdir(os.path.join(d, "Resources", "plugins")):
            return d
        d = os.path.dirname(d)
    return os.path.expanduser("~/Library/Application Support/Steam/steamapps/common/X-Plane 12")


XP_ROOT = _xplane_root()
FMS_DIR = os.path.join(XP_ROOT, "Output", "FMS plans")
FMS_REPO_DIR = os.path.join(REPO, "resources", "SBBI", "flight-plans")
DEBRIEF_DIR = os.path.join(REPO, "outputs", "debriefs")
TAXA_PADRAO = 210  # palavras por minuto (mais rápido que o normal, 185)
PAUSA_ENTRE_FALAS = 0.35  # segundos de silêncio entre uma fala e a próxima
VOZ_PADRAO = "faber"  # Piper neural pt-BR; cai para Eddy (macOS) se faltar
MAGVAR_PADRAO = -21.5  # Curitiba, ~21,5° W

DIGITOS = {"0": "zero", "1": "um", "2": "dois", "3": "três", "4": "quatro",
           "5": "cinco", "6": "meia", "7": "sete", "8": "oito", "9": "nove"}


# --------------------------------------------------------------------------- util
def carregar():
    with open(os.path.join(BASE, "profiles.json"), encoding="utf-8") as f:
        perfis = json.load(f)
    with open(os.path.join(BASE, "route.json"), encoding="utf-8") as f:
        rota = json.load(f)
    return perfis, rota


def dist_nm(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 3440.065 * math.asin(math.sqrt(a))


def rumo(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    x = math.sin(dl) * math.cos(p2)
    y = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(x, y)) + 360) % 360


def magnetico(verdadeiro, magvar):
    """magvar do X-Plane: negativo = oeste. Magnético = verdadeiro - magvar."""
    m = round(verdadeiro - magvar) % 360
    return 360 if m == 0 else m


def digitos(n, casas=3):
    return " ".join(DIGITOS[c] for c in f"{int(n):0{casas}d}")


def alt_falada(ft, ta):
    ft = int(round(ft / 100.0) * 100)
    if ft > ta:
        return f"nível {digitos(ft // 100)}, {ft} pés"
    return f"{ft} pés"


FONETICO = {"A": "Alfa", "B": "Bravo", "C": "Charlie", "D": "Delta", "E": "Echo", "F": "Foxtrot", "G": "Golf",
            "H": "Hotel", "I": "India", "J": "Juliett", "K": "Kilo", "L": "Lima", "M": "Mike", "N": "November",
            "O": "Oscar", "P": "Papa", "Q": "Quebec", "R": "Romeo", "S": "Sierra", "T": "Tango", "U": "Uniform",
            "V": "Victor", "W": "Whiskey", "X": "X-ray", "Y": "Yankee", "Z": "Zulu"}


def fonetico(ident):
    return " ".join(FONETICO.get(c, c) for c in ident.upper())


def freq_falada(mhz):
    inteiro, dec = f"{mhz:.2f}".split(".")
    return " ".join(DIGITOS[c] for c in inteiro) + " decimal " + " ".join(DIGITOS[c] for c in dec)


def num(x, casas=1):
    """Número com vírgula decimal, para a fala em pt-BR."""
    return f"{x:.{casas}f}".replace(".", ",")


def faixa(valor, tol_erro, tol_ok):
    """Histerese: erro acima de tol_erro, ok abaixo de tol_ok, neutro entre os dois."""
    v = abs(valor)
    return "erro" if v > tol_erro else "ok" if v < tol_ok else "neutro"


def dif_ang(a, b):
    """Diferença a - b em graus, entre -180 e 180."""
    return (a - b + 540) % 360 - 180


def com_unidades(texto):
    """Versão do terminal: acrescenta a abreviação das unidades faladas."""
    t = texto.replace("pés por minuto", "\x00")
    t = re.sub(r"\bpés\b", "pés (ft)", t)
    t = t.replace("\x00", "pés por minuto (ft/min)")
    t = re.sub(r"\bnós\b", "nós (kt)", t)
    t = re.sub(r"milhas náuticas", "milhas náuticas (NM)", t)
    t = re.sub(r"\bgraus Fahrenheit\b", "graus Fahrenheit (°F)", t)
    t = re.sub(r"\bgraus Celsius\b", "graus Celsius (°C)", t)
    t = re.sub(r"\bgraus\b(?! Fahrenheit| Celsius)", "graus (°)", t)
    t = re.sub(r"\bmegahertz\b", "megahertz (MHz)", t)
    t = re.sub(r"\bhectopascais\b", "hectopascais (hPa)", t)
    t = re.sub(r"\bpolegadas\b", "polegadas (inHg)", t)
    return t


def pernas(ap, fixos, magvar=MAGVAR_PADRAO):
    pts = [dict(id=ap["icao"], lat=ap["lat"], lon=ap["lon"])] + fixos + \
          [dict(id=ap["icao"], lat=ap["lat"], lon=ap["lon"])]
    out = []
    for a, b in zip(pts, pts[1:]):
        out.append(dict(de=a["id"], para=b["id"],
                        nm=dist_nm(a["lat"], a["lon"], b["lat"], b["lon"]),
                        proa=magnetico(rumo(a["lat"], a["lon"], b["lat"], b["lon"]), magvar)))
    return out


# --------------------------------------------------------------------------- voz
VOZ_DIR = os.path.join(BASE, "voice")
PIPER_PY = os.path.join(VOZ_DIR, ".venv", "bin", "python")
PIPER_VOZES = {"faber": "pt_BR-faber-medium.onnx", "cadu": "pt_BR-cadu-medium.onnx"}


def modelo_piper(nome):
    arq = PIPER_VOZES.get(nome.lower())
    caminho = arq and os.path.join(VOZ_DIR, "models", arq)
    if caminho and os.path.exists(caminho) and os.path.exists(PIPER_PY):
        return caminho
    return None


class Voz:
    """Fila de fala. Vozes neurais Piper (faber, cadu) ou vozes do macOS (Eddy, Luciana...)."""

    def __init__(self, voz=VOZ_PADRAO, taxa=TAXA_PADRAO, mudo=False):
        self.voz, self.taxa, self.mudo = voz, taxa, mudo
        self.fila = queue.Queue()
        self.relogio = None  # função que devolve o tempo exibido no terminal
        self.piper = None
        if not mudo and modelo_piper(voz):
            self._iniciar_piper()
        elif not mudo and voz.lower() in PIPER_VOZES:
            print(f"Voz Piper '{voz}' não instalada; usando Eddy do macOS.")
            self.voz = "Eddy"
        threading.Thread(target=self._loop, daemon=True).start()

    def _iniciar_piper(self):
        escala = round(185 / max(self.taxa, 80), 2)  # 210 ppm -> length_scale 0.88
        try:
            self.piper = subprocess.Popen(
                [PIPER_PY, "-I", os.path.join(VOZ_DIR, "piper_server.py"), modelo_piper(self.voz), str(escala)],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)
            if self.piper.stdout.readline().strip() != "pronto":
                raise RuntimeError("servidor Piper não respondeu")
        except Exception as e:
            print(f"Piper indisponível ({e}); usando Eddy do macOS.")
            self.piper, self.voz = None, "Eddy"

    def falar(self, texto, urgente=False):
        carimbo = self.relogio() if self.relogio else datetime.datetime.now().strftime("%H:%M:%S")
        print(f"[{carimbo}] {com_unidades(texto)}", flush=True)
        if self.mudo:
            return
        if urgente:  # descarta falas antigas para não atrasar callouts
            try:
                while True:
                    self.fila.get_nowait()
                    self.fila.task_done()
            except queue.Empty:
                pass
        self.fila.put(texto)

    def _loop(self):
        while True:
            texto = self.fila.get()
            try:
                # dois-pontos e ponto e vírgula viram pausas curtas de frase
                texto = re.sub(r"\s*[:;]\s*", ". ", texto)
                if self.piper and self.piper.poll() is None:
                    self.piper.stdin.write(texto.replace("\n", " ") + "\n")
                    self.piper.stdin.flush()
                    self.piper.stdout.readline()  # espera terminar de falar
                else:
                    subprocess.run(["say", "-v", self.voz, "-r", str(self.taxa),
                                    texto.replace(". ", ". [[slnc 350]] ")], check=False)
                time.sleep(PAUSA_ENTRE_FALAS)
            finally:
                self.fila.task_done()

    def esperar(self):
        self.fila.join()


# --------------------------------------------------------------------------- X-Plane UDP
DATAREFS = [
    ("lat", "sim/flightmodel/position/latitude"),
    ("lon", "sim/flightmodel/position/longitude"),
    ("alt", "sim/cockpit2/gauges/indicators/altitude_ft_pilot"),
    ("agl_m", "sim/flightmodel/position/y_agl"),
    ("ias", "sim/flightmodel/position/indicated_airspeed"),
    ("vs", "sim/flightmodel/position/vh_ind_fpm"),
    ("gs_ms", "sim/flightmodel/position/groundspeed"),
    ("chao", "sim/flightmodel/failures/onground_any"),
    ("proa", "sim/flightmodel/position/mag_psi"),
    ("magvar", "sim/flightmodel/position/magnetic_variation"),
    ("incl", "sim/flightmodel/position/phi"),
    ("flap", "sim/cockpit2/controls/flap_ratio"),
    ("trem", "sim/cockpit2/controls/gear_handle_down"),
    ("pausa", "sim/time/paused"),
    ("nav1", "sim/cockpit2/radios/actuators/nav1_frequency_hz"),  # 10 kHz: 11650 = 116,50
    ("obs", "sim/cockpit2/radios/actuators/nav1_obs_deg_mag_pilot"),
    ("cdi", "sim/cockpit2/radios/indicators/nav1_hdef_dots_pilot"),
    ("tofrom", "sim/cockpit2/radios/indicators/nav1_flag_from_to_pilot"),  # 1 TO, 2 FROM
    ("baro", "sim/cockpit2/gauges/actuators/barometer_setting_in_hg_pilot"),
    ("qnh_pa", "sim/weather/aircraft/qnh_pas"),
    ("trk", "sim/cockpit2/gauges/indicators/ground_track_mag_pilot"),
    # painel básico (seis instrumentos) e motor
    ("motor", "sim/flightmodel/engine/ENGN_running[0]"),
    ("bussola", "sim/cockpit2/gauges/indicators/compass_heading_deg_mag"),
    ("dg", "sim/cockpit2/gauges/indicators/heading_vacuum_deg_mag_pilot"),
    ("ah_pitch", "sim/cockpit2/gauges/indicators/pitch_vacuum_deg_pilot"),
    ("ah_roll", "sim/cockpit2/gauges/indicators/roll_vacuum_deg_pilot"),
    ("slip", "sim/cockpit2/gauges/indicators/slip_deg"),
    ("vvi", "sim/cockpit2/gauges/indicators/vvi_fpm_pilot"),
    ("asi", "sim/cockpit2/gauges/indicators/airspeed_kts_pilot"),
    # motor (pistão) para potência e mistura
    ("rpm", "sim/cockpit2/engine/indicators/engine_speed_rpm[0]"),
    ("mistura", "sim/cockpit2/engine/actuators/mixture_ratio[0]"),
    ("egt", "sim/cockpit2/engine/indicators/EGT_deg_C[0]"),  # unidade do instrumento (°F no C172)
    ("manete", "sim/cockpit2/engine/actuators/throttle_ratio[0]"),
    # tempo: vento (o mesmo que o GPS mostra) e camadas de nuvens na posição da aeronave
    ("vento_dir", "sim/cockpit2/gauges/indicators/wind_heading_deg_mag"),
    ("vento_kt", "sim/cockpit2/gauges/indicators/wind_speed_kts"),
    ("vis_sm", "sim/weather/aircraft/visibility_reported_sm"),
    # estado da aeronave e GPS
    ("arfagem", "sim/flightmodel/position/theta"),
    ("freio", "sim/cockpit2/controls/parking_brake_ratio"),
    ("bateria", "sim/cockpit2/electrical/battery_on[0]"),
    ("avionicos", "sim/cockpit2/switches/avionics_power_on"),
] + [(f"gps{i}", f"sim/cockpit2/radios/indicators/gps_nav_id[{i}]") for i in range(6)] + [(f"{nome}{i}", f"sim/weather/aircraft/{ref}[{i}]") for i in range(3)
     for nome, ref in (("nuv_base", "cloud_base_msl_m"), ("nuv_topo", "cloud_tops_msl_m"),
                       ("nuv_cob", "cloud_coverage_percent"))]
ESSENCIAIS = [k for k, _ in DATAREFS[:14]]  # sem estes o instrutor não funciona; os demais são opcionais


class FonteXPlane:
    def __init__(self, host="127.0.0.1", porta=49000, freq=5):
        self.addr, self.freq = (host, porta), freq
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("", 0))
        self.sock.settimeout(1.0)
        self.val = {}
        self.ult_assinatura = 0.0
        self._assinar(freq)

    def _assinar(self, freq):
        for i, (_, ref) in enumerate(DATAREFS):
            msg = b"RREF\x00" + struct.pack("<ii400s", freq, i, ref.encode())
            self.sock.sendto(msg, self.addr)
        self.ult_assinatura = time.monotonic()

    def ler(self):
        try:
            data, _ = self.sock.recvfrom(4096)
        except socket.timeout:
            if time.monotonic() - self.ult_assinatura > 5:
                print("… aguardando o X-Plane (rede local, porta 49000)", flush=True)
                self._assinar(self.freq)
            return None
        if data[:4] != b"RREF":
            return None
        for off in range(5, len(data) - 7, 8):
            idx, v = struct.unpack("<if", data[off:off + 8])
            if 0 <= idx < len(DATAREFS):
                self.val[DATAREFS[idx][0]] = v
        if any(k not in self.val for k in ESSENCIAIS):
            return None
        s = dict(self.val)
        s["t"] = time.monotonic()
        s["agl"] = s.pop("agl_m") * 3.28084
        s["gs"] = s.pop("gs_ms") * 1.94384
        if all(f"gps{i}" in s for i in range(6)):
            s["gps_id"] = "".join(chr(int(s.pop(f"gps{i}"))) for i in range(6) if 32 < s.get(f"gps{i}", 0) < 127).strip()
        return s

    def fechar(self):
        try:
            self._assinar(0)
        except OSError:
            pass


# --------------------------------------------------------------------------- instrutor
class Instrutor:
    def __init__(self, perfil, rota, voz):
        self.p, self.voz = perfil, voz
        self.ap = rota["aerodromo"]
        self.fixos = rota["fixos"]
        self.wps = self.fixos + [dict(id=self.ap["icao"], lat=self.ap["lat"], lon=self.ap["lon"])]
        self.ta = self.ap["alt_transicao_ft"]
        self.alt_circuito = self.ap["elev_ft"] + perfil["circuito_agl"]
        self.cruz = perfil["cruzeiro_ft"]
        self.fase = "SOLO"
        self.i = 0
        self.dmin = 1e9
        self.feito = set()
        self.ultimo = {}
        self.alinhado_desde = None
        self.parado_desde = None
        self.ias_max_corrida = 0
        self.vs_ar = 0
        self.t_decolagem = self.t_pouso = self.t_cruzeiro = self.t_descida = None
        self.stats = dict(desvio_alt=0, incl_max=0, toque_fpm=None, arremetidas=0,
                          nao_estabilizado=0, avisos_vel=0, xte_max=0, vetoracoes=0)
        self.vor = rota.get("vor")
        self.erro = set()  # itens com correção pendente (para elogiar quando corrigir)
        self.desde = {}  # desde quando cada item está fora da tolerância
        self.t_passagem = -1e9
        self.check_ok = False
        self.magvar = MAGVAR_PADRAO
        # recursos em teste (check inicial com VOR, vetoração, elogio/correção): só nos perfis marcados
        self.avancado = bool(perfil.get("instrucao_v2"))
        pistas = self.ap["pistas"]
        a, b = pistas[0], pistas[1]
        self.pistas_true = {a["id"]: rumo(a["lat"], a["lon"], b["lat"], b["lon"]),
                            b["id"]: rumo(b["lat"], b["lon"], a["lat"], a["lon"])}

    # -- fala
    def uma_vez(self, chave, texto, urgente=False):
        if chave not in self.feito:
            self.feito.add(chave)
            self.voz.falar(texto, urgente)

    def aviso(self, chave, texto, t, intervalo=40):
        if chave in ("sub_ok", "cruz_ok", "desc_ok") and not self.avancado:
            return
        if t - self.ultimo.get(chave, -1e9) >= intervalo:
            self.ultimo[chave] = t
            self.voz.falar(texto)

    def alt_txt(self, ft):
        return alt_falada(ft, self.ta)

    def monitorar(self, chave, estado, t, msg_erro, msg_ok, intervalo=45, persist=5):
        """Corrige enquanto estiver errado; elogia uma vez quando voltar ao certo.

        estado: "erro", "ok" ou "neutro" (faixa de histerese, não muda nada); bool também vale.
        O erro precisa durar `persist` segundos antes da primeira correção.
        """
        if estado is True:
            estado = "ok"
        elif estado is False:
            estado = "erro"
        if estado == "erro":
            desde = self.desde.setdefault(chave, t)
            if t - desde >= persist:
                self.erro.add(chave)
                self.aviso(chave, msg_erro, t, intervalo)
            return
        self.desde.pop(chave, None)
        if estado == "ok" and chave in self.erro:
            self.erro.discard(chave)
            self.ultimo[chave] = t  # não volta a corrigir logo em seguida
            if self.avancado and msg_ok:
                self.voz.falar(msg_ok)

    def radial_dme(self, lat, lon):
        v = self.vor
        tr = rumo(v["lat"], v["lon"], lat, lon)
        return magnetico(tr, v["declinacao"]), dist_nm(v["lat"], v["lon"], lat, lon)

    # -- navegação
    def restante_nm(self, s):
        if self.i >= len(self.wps):
            return 0.0
        w = self.wps[self.i]
        d = dist_nm(s["lat"], s["lon"], w["lat"], w["lon"])
        for a, b in zip(self.wps[self.i:], self.wps[self.i + 1:]):
            d += dist_nm(a["lat"], a["lon"], b["lat"], b["lon"])
        return d

    def navegar(self, s, magvar, t=0):
        if self.i >= len(self.wps) - 1:  # próximo ponto já é o aeródromo
            return
        w = self.wps[self.i]
        nxt = self.wps[self.i + 1]
        d = dist_nm(s["lat"], s["lon"], w["lat"], w["lon"])
        gs = max(s["gs"], 40)
        proa_prox = magnetico(rumo(w["lat"], w["lon"], nxt["lat"], nxt["lon"]), magvar)
        perna = dist_nm(w["lat"], w["lon"], nxt["lat"], nxt["lon"])
        nome_prox = "Bacacheri" if nxt["id"] == self.ap["icao"] else nxt["id"]
        if d / gs * 60 < 1.0 and d < 4:
            self.uma_vez(f"wp{self.i}-1min",
                         f"Um minuto para {w['id']}. Em seguida, proa {digitos(proa_prox)} graus para {nome_prox}.")
        self.dmin = min(self.dmin, d)
        if d < self.p["passagem_nm"] or (d < 3 and d > self.dmin + 0.3):
            pos = ""
            if self.vor:
                r, dme = self.radial_dme(w["lat"], w["lon"])
                pos = f" Posição: radial {digitos(r)} graus de {self.vor['id']}, {dme:.0f} milhas náuticas DME."
            self.voz.falar(f"{w['id']} bloqueado. Proa {digitos(proa_prox)} graus, "
                           f"{perna:.0f} milhas náuticas para {nome_prox}.{pos}")
            self.i += 1
            self.dmin = 1e9
            self.t_passagem = t

    def vetorar(self, s, t, magvar):
        """Como um controlador: se sair da rota, informa o lado, a distância e a proa para interceptar."""
        if not self.avancado or self.i >= len(self.wps) or s["agl"] < 800 or t - self.t_passagem < 30:
            return
        b = self.wps[self.i]
        nome = "Bacacheri" if b["id"] == self.ap["icao"] else b["id"]
        proa = s["proa"]
        trk = s.get("trk", proa)
        wca = dif_ang(proa, trk)  # correção de vento atual
        if self.i == 0:  # primeira perna: direto ao fixo, sem trilha definida
            alvo = magnetico(rumo(s["lat"], s["lon"], b["lat"], b["lon"]), magvar)
            proa_rec = round(alvo + wca) % 360 or 360
            erro = dif_ang(trk, alvo)
            lado = "direita" if dif_ang(proa_rec, proa) > 0 else "esquerda"
            self.monitorar("rota", faixa(erro, 12, 6), t,
                           f"Curve à {lado}, proa {digitos(proa_rec)} graus, direto {nome}.",
                           f"Proa {digitos(proa_rec)} graus, direto {nome}. Correto, mantenha.", 40)
            return
        a = self.wps[self.i - 1]
        k = 60 * math.cos(math.radians(a["lat"]))
        bx, by = (b["lon"] - a["lon"]) * k, (b["lat"] - a["lat"]) * 60
        px, py = (s["lon"] - a["lon"]) * k, (s["lat"] - a["lat"]) * 60
        leg = math.hypot(bx, by) or 1
        xte = (bx * py - by * px) / leg  # > 0: à esquerda da rota
        self.stats["xte_max"] = max(self.stats["xte_max"], abs(xte))
        curso = magnetico(rumo(a["lat"], a["lon"], b["lat"], b["lon"]), magvar)
        lim = max(0.5, self.p["passagem_nm"] * 0.6)
        if abs(xte) > lim:
            ang = min(45, 20 + 10 * abs(xte))
            intercept = curso + (ang if xte > 0 else -ang)
            proa_rec = round(intercept + wca) % 360 or 360
            lado_rota = "à esquerda" if xte > 0 else "à direita"
            giro = dif_ang(proa_rec, proa)
            acao = (f"Mantenha proa {digitos(proa_rec)} graus, interceptando" if abs(giro) < 6 else
                    f"Curve à {'direita' if giro > 0 else 'esquerda'}, proa {digitos(proa_rec)} graus para interceptar")
            if "rota" not in self.erro:
                self.stats["vetoracoes"] += 1
            self.monitorar("rota", False, t,
                           f"Fora da rota: {num(abs(xte))} milhas náuticas {lado_rota} da rota para {nome}. {acao}.", "", 40)
        elif abs(xte) < 0.3 or "rota" not in self.erro:
            proa_rec = round(curso + wca) % 360 or 360
            erro_trk = dif_ang(trk, curso)
            if abs(xte) < 0.3 and "rota" in self.erro:
                self.erro.discard("trk")
                self.monitorar("rota", True, t, "",
                               f"Rota interceptada. Proa {digitos(proa_rec)} graus para {nome}. Muito bem, mantenha.")
            elif "rota" not in self.erro:
                self.monitorar("trk", faixa(erro_trk, 15, 8), t,
                               f"Trajetória {digitos(round(trk) % 360 or 360)} graus, a rota é {digitos(curso)} graus. "
                               f"Corrija para proa {digitos(proa_rec)} graus.",
                               f"Trajetória corrigida, proa {digitos(proa_rec)} graus. Mantenha.", 45)

    def tod_nm(self, alt):
        perda = max(alt, self.cruz) - self.alt_circuito
        # regra 3:1 + chegar na altitude de circuito ~4 NM antes do aeródromo
        return perda / 1000.0 * 3 + 4 + self.p["margem_tod_nm"]

    # -- ciclo principal
    def update(self, s):
        if s.get("pausa", 0) > 0.5:
            return
        t = s["t"]
        p = self.p
        chao = s["chao"] > 0.5
        # X-Plane: magnetic_variation vem positiva para oeste (ex.: +21 em Curitiba).
        # Internamente usamos a convenção negativa = oeste (magnético = verdadeiro - magvar).
        magvar = -s["magvar"] if s.get("magvar") else MAGVAR_PADRAO
        self.magvar = magvar
        d_ap = dist_nm(s["lat"], s["lon"], self.ap["lat"], self.ap["lon"])
        if not chao:
            self.vs_ar = s["vs"]
            self.stats["incl_max"] = max(self.stats["incl_max"], abs(s["incl"]))
            if self.fase not in ("SOLO", "DECOLAGEM"):
                self.vigiar_ar(s, t)

        getattr(self, "fase_" + self.fase.lower())(s, t, chao, d_ap, magvar)
        if not chao and (self.fase in ("SUBIDA", "CRUZEIRO", "DESCIDA") or (self.fase == "APROXIMACAO" and d_ap > 6)):
            self.vetorar(s, t, magvar)
        if self.avancado and self.p.get("motor_ref") and s.get("rpm") is not None:
            self.motor_flapes(s, t, chao, d_ap, magvar)
        if self.avancado and s.get("vento_kt") is not None:
            self.tempo(s, t, chao, d_ap, magvar)
        if self.avancado:
            self.coach_decolagem(s, t, chao)
            if self.fase == "APROXIMACAO" and not chao:
                self.coach_final(s, t)

    # -- vento e nuvens
    def componentes(self, vento_dir, vento_kt, rumo_mag):
        """(proa(+)/cauda(-), través(+ da direita)) em nós para um rumo magnético."""
        a = math.radians(dif_ang(vento_dir, rumo_mag))
        return vento_kt * math.cos(a), vento_kt * math.sin(a)

    def txt_vento(self, s):
        return f"vento de {digitos(round(s['vento_dir']) % 360 or 360)} graus com {s['vento_kt']:.0f} nós"

    def txt_componentes(self, s, rumo_mag, tas):
        prova, traves = self.componentes(s["vento_dir"], s["vento_kt"], rumo_mag)
        partes = [f"{'Vento de proa' if prova >= 0 else 'Vento de cauda'} de {abs(prova):.0f} nós"]
        if abs(traves) >= 3:
            wca = math.degrees(math.asin(max(-1, min(1, traves / max(tas, 40)))))
            partes.append(f"través de {abs(traves):.0f} nós da {'direita' if traves > 0 else 'esquerda'}")
            partes.append(f"corrija cerca de {abs(wca):.0f} graus para a {'direita' if traves > 0 else 'esquerda'}, "
                          f"proa {digitos(round(rumo_mag + wca) % 360 or 360)} graus")
        return ", ".join(partes)

    def camadas(self, s):
        """Camadas significativas (cobertura >= 25%): lista de (base_ft, topo_ft, cobertura%)."""
        out = []
        for i in range(3):
            cob, base, topo = s.get(f"nuv_cob{i}"), s.get(f"nuv_base{i}"), s.get(f"nuv_topo{i}")
            if cob is None or base is None or cob < 25 or base <= 0:
                continue
            out.append((base * 3.28084, max(topo, base) * 3.28084, cob))
        return sorted(out)

    def altitude_vfr(self, s):
        """Maior altitude VFR (regra semicircular, 1000 pés abaixo da base) que respeite o terreno."""
        for base, topo, cob in self.camadas(s):
            if cob >= 50 and base - 1000 < self.cruz + 500 and topo + 1000 > self.cruz - 500:
                alvo = int((base - 1000 - 500) // 2000 * 2000 + 500)  # par + 500 (rota predominante para oeste)
                if alvo < 5500:
                    alvo = int((base - 1000 - 500) // 1000 * 1000 + 500)  # ímpar + 500, aceitável no treino
                return alvo, base, topo, cob
        return None

    def tempo(self, s, t, chao, d_ap, magvar):
        p = self.p
        msa = 5500  # terreno da rota (Escarpa Devoniana ~4200 pés)
        tas = s["ias"] * (1 + s["alt"] / 1000 * 0.02)
        # vento na pista: componentes e pista favorável (antes do briefing)
        if chao and self.fase == "SOLO" and self.check_ok:
            if s["vento_kt"] < 3:
                self.uma_vez("vento_pista", "Vento calmo em Bacacheri. Qualquer pista; use a um oito ou a três seis.")
            else:
                melhor = None
                for rid, tr in self.pistas_true.items():
                    pr, tv = self.componentes(s["vento_dir"], s["vento_kt"], magnetico(tr, magvar))
                    if melhor is None or pr > melhor[1]:
                        melhor = (rid, pr, tv)
                rid, pr, tv = melhor
                limite = p.get("traves_max_kt", 15)
                self.uma_vez("vento_pista",
                             f"Vento em Bacacheri: {self.txt_vento(s)}. Pista favorável {digitos(int(rid), 2)}, "
                             f"vento de proa de {max(pr, 0):.0f} nós e través de {abs(tv):.0f} nós "
                             f"da {'direita' if tv > 0 else 'esquerda'}."
                             + (f" Atenção: través acima do demonstrado de {limite} nós." if abs(tv) > limite else ""))
            # nuvens e visibilidade antes de decolar (VFR)
            if p.get("regra") == "VFR":
                vis_km = s.get("vis_sm", 10) * 1.609
                vfr = self.altitude_vfr(s)
                if vis_km < 5:
                    self.uma_vez("vis_solo", f"Visibilidade de {num(vis_km)} quilômetros, abaixo do mínimo VFR "
                                             "de 5 quilômetros. Não decole em VFR.")
                if vfr:
                    alvo, base, topo, cob = vfr
                    if alvo < msa:
                        self.uma_vez("nuv_solo", f"Camada de nuvens com base em {base:.0f} pés e cobertura de "
                                                 f"{cob:.0f} por cento. Teto baixo demais para a rota VFR sobre a serra, "
                                                 f"que pede no mínimo {msa} pés. Recomendo não decolar ou fazer só "
                                                 f"circuitos em Bacacheri.")
                    else:
                        self.uma_vez("nuv_solo", f"Camada de nuvens com base em {base:.0f} pés e cobertura de "
                                                 f"{cob:.0f} por cento. Para manter VFR, o cruzeiro será em "
                                                 f"{self.alt_txt(alvo)}, mil pés abaixo da base.")
                        self.nova_altitude(alvo, anunciar=False)
                elif self.camadas(s):
                    b, tp, cb = self.camadas(s)[0]
                    self.uma_vez("nuv_solo", f"Nuvens com base em {b:.0f} pés e cobertura de {cb:.0f} por cento. "
                                             f"A altitude planejada mantém separação VFR.")
        if chao:
            return
        # vento em rota: na perna atual e quando mudar bastante
        if self.fase in ("SUBIDA", "CRUZEIRO", "DESCIDA") and self.i < len(self.wps) and s["agl"] > 1000:
            b = self.wps[self.i]
            a = self.wps[self.i - 1] if self.i > 0 else dict(lat=s["lat"], lon=s["lon"])
            rumo_mag = magnetico(rumo(a["lat"], a["lon"], b["lat"], b["lon"]), magvar)
            ref = self.ultimo.get("vento_ref")
            mudou = ref is None or abs(dif_ang(s["vento_dir"], ref[0])) > 30 or abs(s["vento_kt"] - ref[1]) > 8
            perna = self.ultimo.get("vento_perna") != self.i
            if s["vento_kt"] >= 5 and (perna or mudou) and t - self.ultimo.get("vento_fala", -1e9) > 90:
                self.ultimo["vento_ref"] = (s["vento_dir"], s["vento_kt"])
                self.ultimo["vento_perna"] = self.i
                self.ultimo["vento_fala"] = t
                nome = "Bacacheri" if b["id"] == self.ap["icao"] else b["id"]
                self.voz.falar(f"{'Vento mudou: ' if (mudou and not perna) else 'Vento na perna para ' + nome + ': '}"
                               f"{self.txt_vento(s)}. {self.txt_componentes(s, rumo_mag, tas)}.")
        # nuvens em voo (VFR): separação vertical e nova altitude se a base baixar
        if p.get("regra") == "VFR" and self.fase in ("SUBIDA", "CRUZEIRO"):
            for base, topo, cob in self.camadas(s):
                if cob >= 50 and base - 1000 < s["alt"] < topo + 1000:
                    acima = s["alt"] > topo
                    self.aviso("nuv_perto",
                               f"Nuvens a menos de mil pés: camada de {base:.0f} a {topo:.0f} pés, cobertura de "
                               f"{cob:.0f} por cento. " + ("Suba para manter mil pés acima do topo."
                                                         if acima else
                                                         f"Desça para no máximo {base - 1000:.0f} pés."), t, 45)
                    break
            vfr = self.altitude_vfr(s)
            if vfr and vfr[0] < self.cruz:
                alvo, base, topo, cob = vfr
                if alvo >= msa:
                    self.nova_altitude(alvo, motivo=f"nuvens com base em {base:.0f} pés")
                else:
                    self.aviso("teto_baixo", f"Teto de {base:.0f} pés à frente, baixo demais para o terreno da rota, "
                                             f"que pede {msa} pés. Desvie pela área mais aberta do mapa ou retorne "
                                             f"para Bacacheri, proa {digitos(magnetico(rumo(s['lat'], s['lon'], self.ap['lat'], self.ap['lon']), magvar))} graus.",
                               t, 90)
            vis_km = s.get("vis_sm", 10) * 1.609
            if vis_km < 5:
                self.aviso("vis", f"Visibilidade de {num(vis_km)} quilômetros, abaixo do mínimo VFR de 5. "
                                  f"Considere desviar ou retornar.", t, 120)

    def nova_altitude(self, alvo, motivo="", anunciar=True):
        if alvo == self.cruz:
            return
        self.cruz = alvo
        self.erro.discard("alt")
        if anunciar:
            self.voz.falar(f"Nova altitude de cruzeiro por causa de {motivo}: {self.alt_txt(alvo)}. "
                           f"Desça com cerca de 500 pés por minuto.")
        if self.fase == "CRUZEIRO":
            self.t_cruzeiro = None
            self.fase = "SUBIDA"  # volta a nivelar na nova altitude

    # -- potência, mistura e flapes (referências do perfil da aeronave)
    def flap_graus(self, s):
        return s.get("flap", 0) * self.p["flapes"]["max_graus"]

    def motor_flapes(self, s, t, chao, d_ap, magvar):
        m, fl = self.p["motor_ref"], self.p["flapes"]
        rpm, mist, egt, manete = s["rpm"], s.get("mistura", 1), s.get("egt", 0), s.get("manete", 0)
        graus = self.flap_graus(s)
        un = "graus Fahrenheit" if m.get("egt_unidade") == "F" else "graus Celsius"
        fase = self.fase
        # limites, em qualquer fase no ar
        if not chao:
            if rpm > m["rpm_max"] - 50:
                self.aviso("rpm_max", f"RPM {rpm:.0f}, perto da linha vermelha de {m['rpm_max']} RPM. Reduza a manete.", t, 20)
            vfe_ok = next((v for g_lim, v in fl["vfe"] if graus <= g_lim + 0.5), fl["vfe"][-1][1])
            for _ in [0]:
                vfe = vfe_ok
                if graus > 1 and s["ias"] > vfe + 3:
                    self.aviso("vfe", f"Velocidade {s['ias']:.0f} nós com flapes {graus:.0f} graus. "
                                      f"Máximo {vfe} nós nessa posição. Reduza ou recolha os flapes.", t, 15)
                    break
        # solo: flapes e mistura para a decolagem
        if fase == "DECOLAGEM" and s["ias"] > 30 and manete > 0.95:
            if rpm < m["rpm_decolagem_min"]:
                self.aviso("rpm_dec", f"RPM {rpm:.0f}, baixo para potência máxima. Empobreça a mistura até o máximo RPM.", t, 20)
            else:
                self.uma_vez("rpm_dec_ok", f"Potência máxima, {rpm:.0f} RPM. Correto.")
        # subida: flapes recolhidos, potência máxima, mistura para máximo RPM
        if fase == "SUBIDA" and s["agl"] > self.p["flap_up_agl"] and s["ias"] > fl["recolher_acima_kt"]:
            self.monitorar("flap_sub", faixa(graus, 2, 1), t,
                           f"Flapes ainda em {graus:.0f} graus. Recolha os flapes, já acima de {fl['recolher_acima_kt']} nós.",
                           "Flapes recolhidos. Correto.", 30, 4)
            if s["agl"] > 500 and manete < 0.9:
                self.aviso("pot_sub", f"Na subida use potência máxima: manete toda à frente. Agora {rpm:.0f} RPM.", t, 60)
            if s["alt"] > 4000 and mist > 0.98:
                self.uma_vez("mist_sub", m["subida"] + ".")
        # cruzeiro: RPM de referência e mistura pelo EGT
        if fase == "CRUZEIRO" and self.t_cruzeiro:
            tc = t - self.t_cruzeiro
            lo, hi = m["cruzeiro_rpm"]
            if tc > 20:
                self.uma_vez("pot_cruz", f"Potência de cruzeiro: cerca de {m['cruzeiro_alvo']} RPM, entre {lo} e {hi} RPM. "
                                         f"Depois empobreça a mistura devagar até o pico de EGT e enriqueça "
                                         f"até a EGT cair cerca de {m['egt_rico_pico']} {un}.")
            if tc > 45:
                fora = rpm - hi if rpm > hi else lo - rpm if rpm < lo else 0
                estado = "erro" if fora > 40 else "ok" if fora == 0 else "neutro"
                self.monitorar("rpm_cruz", estado, t,
                               f"RPM {rpm:.0f}, {'acima' if rpm > hi else 'abaixo'} da faixa de cruzeiro de {lo} a {hi} RPM. "
                               f"Ajuste para cerca de {m['cruzeiro_alvo']} RPM.",
                               f"RPM {rpm:.0f}, potência de cruzeiro correta.", 60, 8)
            # mistura: acompanha o pico de EGT enquanto o piloto empobrece
            ref = self.ultimo.get("egt_cond")
            if ref is None or abs(rpm - ref[0]) > 100 or abs(s["alt"] - ref[1]) > 500:
                self.ultimo["egt_cond"] = (rpm, s["alt"])
                self.ultimo["egt_pico"] = 0
            if mist < self.ultimo.get("mist_ref", 2) - 0.005:
                self.ultimo["egt_pico"] = max(self.ultimo.get("egt_pico", 0), egt)
                self.ultimo["mist_mudou"] = t
            self.ultimo["mist_ref"] = mist
            self.ultimo["egt_pico"] = max(self.ultimo.get("egt_pico", 0), egt) if mist < 0.98 else self.ultimo.get("egt_pico", 0)
            if tc > 120 and mist > 0.98:
                self.monitorar("mist", "erro", t,
                               f"Mistura toda rica em cruzeiro. Empobreça até o pico de EGT e enriqueça "
                               f"até cair cerca de {m['egt_rico_pico']} {un}. Isso economiza combustível.", "", 90, 10)
            elif tc > 120 and t - self.ultimo.get("mist_mudou", 0) > 15 and self.ultimo.get("egt_pico"):
                abaixo = self.ultimo["egt_pico"] - egt
                if abaixo < 8:
                    self.monitorar("mist", "erro", t,
                                   f"EGT no pico, {egt:.0f} {un}. Enriqueça um pouco, até cair cerca de "
                                   f"{m['egt_rico_pico']} {un}.", "", 60, 10)
                elif abaixo <= m["egt_rico_pico"] * 2:
                    if "mist" in self.erro or "mist_ok" not in self.feito:
                        self.erro.discard("mist")
                        self.uma_vez("mist_ok", f"Mistura bem ajustada, cerca de {abaixo:.0f} {un} do lado rico do pico. "
                                                f"Mantenha.")
        # descida: mistura enriquecendo; aproximação: mistura rica e flapes por estágio
        if fase == "APROXIMACAO" and not chao:
            if d_ap < 5:
                self.monitorar("mist_pouso", faixa(1 - mist, 0.08, 0.03), t,
                               "Mistura rica para o pouso.", "Mistura rica. Correto.", 45, 5)
            etapas = fl["etapas"]  # [graus, distância NM, altura máx AGL, velocidade, texto]
            for graus_alvo, dist, agl_max, vel, texto in etapas:
                chave = f"etapa{graus_alvo}"
                if d_ap < dist and s["agl"] < agl_max and f"{chave}_ok" not in self.feito:
                    self.uma_vez(chave, texto)
                    if abs(graus - graus_alvo) <= 3:
                        self.uma_vez(f"{chave}_ok", f"Flapes {graus_alvo} graus confirmados. {vel} nós.")
                    break
        if fase == "POUSO" and s["ias"] < 40:
            self.ultimo.setdefault("pouso_lento", t)
            self.monitorar("flap_pouso", faixa(graus, 2, 1) if t - self.ultimo["pouso_lento"] > 20 else "neutro", t,
                           f"Flapes ainda em {graus:.0f} graus. Recolha os flapes no táxi.",
                           "Flapes recolhidos. Correto.", 45, 2)

    def sugestao_rpm(self, s, dv):
        m = self.p.get("motor_ref")
        if not (self.avancado and m and s.get("rpm")):
            return "Reduza um pouco a potência." if dv > 0 else "Aumente um pouco a potência."
        lo, hi = m["cruzeiro_rpm"]
        alvo = int(round(min(max(s["rpm"] + (-100 if dv > 0 else 100), lo), hi), -1))
        return f"{'Reduza' if dv > 0 else 'Aumente'} para cerca de {alvo} RPM."

    def vigiar_ar(self, s, t):
        p = self.p
        if s["agl"] > 300 and abs(s["incl"]) > 32:
            self.aviso("incl", "Inclinação acima de trinta graus. Nivele as asas.", t, 25)
        if s["ias"] > p["v_max"]:
            self.aviso("vmax", f"Velocidade acima do limite estrutural de {p['v_max']} nós. Reduza.", t, 20)
        if p["limite_250"] and s["alt"] < 10000 and s["ias"] > 258:
            self.aviso("250", "Limite de 250 nós abaixo do nível cem.", t, 30)
            self.stats["avisos_vel"] += 1

    def fase_solo(self, s, t, chao, d_ap, magvar):
        p = self.p
        self.uma_vez("inicio",
                     f"Olá. Instrução no {p['nome']}, saindo e voltando para Bacacheri. "
                     f"Rota KIBOG, UTGED, RORIB, OGMAB, GEMOD, LOMIB e LUPTA. "
                     f"Altitude de cruzeiro {self.alt_txt(self.cruz)}. "
                     f"Carregue o plano {p['fms']} no GPS. Alinhe na pista e pare para o briefing de decolagem.")
        if not chao:
            self.fase = "SUBIDA"
            self.t_decolagem = t
            return
        self.check_inicial(s, t)
        alinhada = None
        for rid, tr in self.pistas_true.items():
            if abs((magnetico(tr, magvar) - s["proa"] + 180) % 360 - 180) < 12:
                alinhada = rid
        if alinhada and d_ap < 1.5 and s["gs"] < 3:
            self.alinhado_desde = self.alinhado_desde or t
            if t - self.alinhado_desde > 3:
                if self.avancado and self.vor and not self.check_ok:
                    return  # o próprio check conduz os passos; briefing só depois
                extra = (" " + p["motor_ref"]["decolagem"] + ".") if self.avancado and p.get("motor_ref") else ""
                self.uma_vez("briefing", f"Alinhado na pista {digitos(int(alinhada), 2)}. " + p["briefing"] + extra
                             + " Quando quiser, potência de decolagem.")
        else:
            self.alinhado_desde = None
        if s["ias"] > 25 and alinhada:
            self.fase = "DECOLAGEM"
            self.ias_max_corrida = s["ias"]
            self.voz.falar("Velocímetro vivo. Instrumentos do motor no verde. Mantenha a reta com os pedais.", True)

    def na_pista(self, s):
        """Id da pista se a aeronave estiver sobre ela (eixo ± 25 m), senão None."""
        a, b = self.ap["pistas"]
        k = 60 * 1852 * math.cos(math.radians(a["lat"]))
        bx, by = (b["lon"] - a["lon"]) * k, (b["lat"] - a["lat"]) * 60 * 1852
        px, py = (s["lon"] - a["lon"]) * k, (s["lat"] - a["lat"]) * 60 * 1852
        comp = math.hypot(bx, by)
        ao_longo = (px * bx + py * by) / comp
        lateral = abs(bx * py - by * px) / comp
        if lateral > 25 or not (-60 < ao_longo < comp + 60):
            return None
        tr = rumo(a["lat"], a["lon"], b["lat"], b["lon"])
        return a["id"] if abs(dif_ang(s["proa"], magnetico(tr, self.magvar))) < 90 else b["id"]

    def geometria(self, rid, s):
        """Posição relativa à pista rid: (ao_longo_m desde a cabeceira, lateral_m >0 = à esquerda, proa_pista_mag)."""
        a, b = self.ap["pistas"]
        thr, fim = (a, b) if a["id"] == rid else (b, a)
        k = 60 * 1852 * math.cos(math.radians(thr["lat"]))
        ux, uy = (fim["lon"] - thr["lon"]) * k, (fim["lat"] - thr["lat"]) * 60 * 1852
        comp = math.hypot(ux, uy)
        ux, uy = ux / comp, uy / comp
        px, py = (s["lon"] - thr["lon"]) * k, (s["lat"] - thr["lat"]) * 60 * 1852
        ao_longo = px * ux + py * uy
        lateral = ux * py - uy * px
        proa = magnetico(rumo(thr["lat"], thr["lon"], fim["lat"], fim["lon"]), self.magvar)
        return ao_longo, lateral, proa, comp

    def pista_alinhada(self, s, tol=30):
        for rid in (p["id"] for p in self.ap["pistas"]):
            _, _, proa, _ = self.geometria(rid, s)
            if abs(dif_ang(s.get("trk", s["proa"]), proa)) < tol:
                return rid
        return None

    def txt_lado(self, lateral_m):
        return f"{abs(lateral_m):.0f} metros à {'esquerda' if lateral_m > 0 else 'direita'} do eixo"

    # -- decolagem: alinhamento, pedais, velocidades e atitude
    def coach_decolagem(self, s, t, chao):
        ref = self.p.get("decolagem_ref")
        if not ref:
            return
        if self.fase == "SOLO" and chao and self.check_ok:
            rid = self.na_pista(s)
            if rid and s["gs"] < 3:
                _, lat, proa_p, _ = self.geometria(rid, s)
                d = dif_ang(proa_p, s["proa"])
                if abs(d) > 4 or abs(lat) > 6:
                    partes = []
                    if abs(d) > 4:
                        partes.append(f"proa {digitos(round(s['proa']) % 360 or 360)} graus, a pista é "
                                      f"{digitos(proa_p)} graus: corrija {abs(d):.0f} graus para a "
                                      f"{'direita' if d > 0 else 'esquerda'}")
                    if abs(lat) > 6:
                        partes.append(f"você está {self.txt_lado(lat)}")
                    self.monitorar("alinh_dec", "erro", t, "Alinhamento: " + "; ".join(partes) + ".", "", 15, 2)
                else:
                    self.monitorar("alinh_dec", "ok", t, "", "Alinhado no eixo da pista. Correto.")
        if self.fase == "DECOLAGEM" and chao:
            rid = self.na_pista(s) or self.pista_alinhada(s, 20)
            if rid:
                _, lat, proa_p, _ = self.geometria(rid, s)
                d = dif_ang(s["proa"], proa_p)
                if s["gs"] > 10 and (abs(d) > 4 or abs(lat) > 8):
                    pe = "esquerdo" if (d > 0 or lat < -8) else "direito"
                    self.aviso("eixo_dec", f"Pé {pe}, mantenha o eixo.", t, 4)
            if s["ias"] >= ref["callout_kt"]:
                self.uma_vez("dec_40", f"{ref['callout_kt']} nós. Manche neutro, mantenha o eixo nos pedais.", True)
        if self.fase == "SUBIDA" and not chao and s["agl"] < 700 and s.get("arfagem") is not None:
            alvo = ref["pitch_subida"]
            d = s["arfagem"] - alvo
            self.monitorar("pitch_sub", faixa(d, 4, 2), t,
                           f"Atitude {s['arfagem']:.0f} graus. Mantenha cerca de {alvo} graus de nariz para cima "
                           f"para {self.p['v_subida']} nós." + (" Baixe um pouco o nariz." if d > 0 else " Levante um pouco o nariz."),
                           f"Atitude de {alvo} graus, correta. Mantenha.", 12, 3)

    # -- pouso: rampa, eixo, velocidade, razão e flapes calculados a cada instante
    def coach_final(self, s, t):
        ref = self.p.get("pouso_ref")
        if not ref or s["agl"] < 60:
            return
        rid = self.pista_alinhada(s, 30)
        if not rid:
            return
        ao_longo, lat, proa_p, comp = self.geometria(rid, s)
        mira = ref.get("deslocada_m", {}).get(rid, 0) + ref["mira_m"]
        dist_m = mira - ao_longo
        if dist_m < 200 or dist_m > 5.5 * 1852:
            return
        d_nm = dist_m / 1852
        alvo_agl = math.tan(math.radians(ref["rampa_graus"])) * dist_m * 3.28084
        desvio = s["agl"] - alvo_agl
        razao = int(round(max(s["gs"], 40) * 101.27 * math.tan(math.radians(ref["rampa_graus"])), -1))
        fl = self.p.get("flapes", {})
        graus = self.flap_graus(s) if fl else 0
        v_alvo = ref["v_final"] if graus >= fl.get("max_graus", 30) - 2 else ref["v_aprox"]
        trk = s.get("trk", s["proa"])
        wca = dif_ang(s["proa"], trk)
        corr = max(-30, min(30, -lat / 1852 * 60 * 2))  # ~2° por 30 m de desvio, limitado
        proa_rec = round(proa_p + wca - corr) % 360 or 360
        self.uma_vez(f"final_{rid}", f"Final pista {digitos(int(rid), 2)}, proa {digitos(proa_p)} graus. "
                                     f"Rampa de {ref['rampa_graus']} graus: cerca de {razao} pés por minuto "
                                     f"para {s['gs']:.0f} nós de velocidade no solo.")
        ok_rampa = abs(desvio) <= ref["tol_rampa_ft"]
        ok_eixo = abs(lat) <= ref["tol_eixo_m"]
        ok_vel = abs(s["ias"] - v_alvo) <= 5
        if ok_rampa and ok_eixo and ok_vel:
            self.aviso("final_ok", f"{num(d_nm)} milhas náuticas: na rampa, no eixo, {s['ias']:.0f} nós. Mantenha.", t, 20)
            return
        partes = [f"{num(d_nm)} milhas náuticas, {s['agl']:.0f} pés, a rampa pede {alvo_agl:.0f}"]
        if not ok_rampa:
            if desvio > 300:
                partes.append(f"muito alto, {desvio:.0f} pés: potência em marcha lenta e flapes; "
                              f"se não estabilizar até 500 pés, arremeta")
            elif desvio > 0:
                partes.append(f"alto {desvio:.0f} pés: reduza potência, cerca de {razao + 150} pés por minuto")
            elif desvio < -250:
                partes.append(f"muito baixo, {abs(desvio):.0f} pés: nivele com potência até interceptar a rampa")
            else:
                partes.append(f"baixo {abs(desvio):.0f} pés: adicione potência, cerca de {max(razao - 200, 0)} pés por minuto")
        if not ok_eixo:
            partes.append(f"{self.txt_lado(lat)}, proa {digitos(proa_rec)} graus")
        if not ok_vel:
            partes.append(f"{s['ias']:.0f} nós, alvo {v_alvo}")
        self.aviso("final_corr", ". ".join(partes) + ".", t, 10)

    def status(self, s, d_ap):
        pista = self.na_pista(s)
        if pista:
            onde = f"Você está na pista {digitos(int(pista), 2)} de Bacacheri. Faremos o check aqui, antes da decolagem."
        elif d_ap < 1.5:
            onde = "Você está no pátio de Bacacheri. Faremos o check aqui, antes do táxi."
        else:
            onde = f"Você está a {num(d_ap)} milhas náuticas de Bacacheri, fora do aeródromo."
        itens = []
        for chave, sim, nao in (("motor", "motor ligado", "motor desligado"),
                                ("bateria", "bateria ligada", "bateria desligada"),
                                ("avionicos", "aviônicos ligados", "aviônicos desligados"),
                                ("freio", "freio de estacionamento aplicado", "freio de estacionamento solto")):
            if s.get(chave) is not None:
                itens.append(sim if s[chave] > 0.5 else nao)
        return f"Status da aeronave: {', '.join(itens)}. {onde}"

    def itens_check(self, s):
        """Itens do check inicial, em ordem:
        (chave, pré-condição, ok, instrução, confirmação, correção, reverificar_depois).
        'ok' é None quando o X-Plane não fornece o dado (item pulado)."""
        v = self.vor
        r_alvo, dme = self.radial_dme(self.ap["lat"], self.ap["lon"])
        qnh_inhg = s.get("qnh_pa", 101325) / 3386.39
        qnh_hpa = qnh_inhg * 33.8639
        tem = lambda *ks: all(s.get(k) is not None for k in ks)
        lig = lambda k: (s[k] > 0.5) if tem(k) else None
        g = lambda x: digitos(round(x) % 360 or 360)
        motor = s.get("motor", 1) > 0.5
        itens = [
            ("freio", None, lig("freio"),
             "Passo um, freio de estacionamento. Aplique o freio de estacionamento.",
             "Freio de estacionamento aplicado. Correto.",
             "O freio de estacionamento está solto. Aplique o freio.", False),
            ("bateria", None, lig("bateria"),
             "Passo dois, bateria. Ligue a chave master, bateria e alternador.",
             "Bateria ligada. Correto.",
             "A bateria está desligada. Ligue a chave master.", True),
        ]
        baro = s.get("baro", 0)
        itens.append(("altimetro", None, (abs(baro - qnh_inhg) <= 0.02) if tem("baro") else None,
                      f"Passo três, altímetro. Ajuste no QNH {qnh_hpa:.0f} hectopascais, {num(qnh_inhg, 2)} polegadas. "
                      f"Ele deve indicar perto de {self.ap['elev_ft']} pés, a elevação de Bacacheri.",
                      f"Altímetro em {num(qnh_inhg, 2)} polegadas, indicando {s.get('alt', 0):.0f} pés. Correto.",
                      f"O altímetro está em {num(baro, 2)} polegadas. Ajuste para {num(qnh_inhg, 2)} polegadas, "
                      f"QNH {qnh_hpa:.0f} hectopascais.", True))
        itens.append(("motor", None, lig("motor"),
                      "Passo quatro, partida. Dê a partida no motor seguindo o checklist de partida.",
                      f"Motor ligado, {s.get('rpm', 0):.0f} RPM. Correto. Confira a pressão do óleo no verde.",
                      "O motor ainda está desligado. Faça a partida pelo checklist.", True))
        itens.append(("avionicos", "motor", lig("avionicos"),
                      "Passo cinco, aviônicos. Com o motor estabilizado, ligue a chave dos aviônicos.",
                      "Aviônicos ligados. Correto.",
                      "Os aviônicos estão desligados. Ligue a chave dos aviônicos.", True))
        if self.p.get("instrumentos") == "analogico":
            comp, dg = s.get("bussola", 0), s.get("dg", 0)
            d = dif_ang(comp, dg)
            itens.append(("giro", "motor", (abs(d) <= 3) if tem("bussola", "dg") else None,
                          f"Passo seis, giro direcional. A referência é a bússola magnética, que indica {g(comp)} graus. "
                          f"Gire o botão do giro até a mesma proa.",
                          f"Giro direcional em {g(dg)} graus, igual à bússola magnética. Correto. "
                          f"Em voo, confira o giro com a bússola a cada quinze minutos.",
                          f"O giro está em {g(dg)} graus e a bússola em {g(comp)} graus. "
                          f"{'Aumente' if d > 0 else 'Diminua'} a proa do giro em {abs(d):.0f} graus.", True))
            roll, pitch = s.get("ah_roll", 0), s.get("ah_pitch", 0)
            itens.append(("horizonte", "motor", (abs(roll) < 2.5 and abs(pitch) < 5) if tem("ah_roll", "ah_pitch") else None,
                          "Passo sete, horizonte artificial. Aguarde o giroscópio erigir, confira as asas niveladas "
                          "e ajuste o avião miniatura sobre a linha do horizonte.",
                          "Horizonte artificial erigido e nivelado. Correto.",
                          f"O horizonte indica {abs(roll):.0f} graus de inclinação e {pitch:.0f} graus de arfagem. "
                          f"Aguarde erigir ou ajuste o avião miniatura.", True))
            asi, vvi, slip = s.get("asi", 0), s.get("vvi", 0), s.get("slip", 0)
            fora = [n for n, ruim in (("velocímetro", asi > 10), ("variômetro", abs(vvi) > 150),
                                      ("bola do coordenador", abs(slip) > 3)) if ruim]
            itens.append(("demais", "motor", (not fora) if tem("asi", "vvi", "slip") else None,
                          "Passo oito, velocímetro em zero, variômetro em zero e bola do coordenador de curva centrada.",
                          "Velocímetro em zero, variômetro em zero e bola centrada. Correto. "
                          "No táxi, confira o coordenador, o giro e a bússola nas curvas.",
                          "Confira: " + ", ".join(fora) + ".", False))
        nav = s.get("nav1", 0)
        itens.append(("nav1", "avionicos", abs(nav - round(v["freq_mhz"] * 100)) < 1,
                      f"Próximo passo, rádio. Sintonize o NAV 1 no VOR {v['nome']}, {fonetico(v['id'])}, "
                      f"{freq_falada(v['freq_mhz'])} megahertz, e confirme a identificação em código Morse.",
                      f"NAV 1 em {freq_falada(v['freq_mhz'])} megahertz. Correto.",
                      f"O NAV 1 está em {freq_falada(nav / 100)} megahertz. "
                      f"Sintonize {freq_falada(v['freq_mhz'])} megahertz, VOR {v['id']}.", True))
        obs = s.get("obs", 0)
        centro = abs(s.get("cdi", 0)) < 1 and int(round(s.get("tofrom", 0))) == 2
        go = dif_ang(r_alvo, obs)
        itens.append(("obs", "avionicos", abs(go) <= 4,
                      f"Próximo passo, OBS no radial {g(r_alvo)} graus. Bacacheri está nesse radial do VOR, "
                      f"a {num(dme)} milhas náuticas.",
                      f"OBS no radial {g(r_alvo)} graus. Correto. "
                      + ("Agulha centralizada e indicação FROM confirmadas." if centro else
                         "A agulha deve ficar centralizada, com indicação FROM."),
                      f"O OBS está em {g(obs)} graus. Gire {'para a direita' if go > 0 else 'para a esquerda'} "
                      f"até {g(r_alvo)} graus.", True))
        if tem("gps_id"):
            gid = s["gps_id"]
            primeiro = self.fixos[0]["id"]
            ok_gps = gid == primeiro
            atual = f"o GPS aponta para {fonetico(gid) if len(gid) <= 3 else gid}" if gid else "o GPS está sem rota"
            itens.append(("gps", "avionicos", ok_gps,
                          f"Próximo passo, GPS. Carregue o plano {self.p['fms']}: aperte FPL, gire o botão menor até o "
                          f"catálogo de planos de voo, selecione {self.p['fms']} e ative. O primeiro ponto deve ser {primeiro}.",
                          f"GPS com a rota carregada. Próximo ponto {primeiro}. Correto. Confira o CDI no modo GPS.",
                          f"Ainda não: {atual}. A rota deve começar em {primeiro}. Carregue e ative o plano {self.p['fms']}"
                          + (" e desligue o modo OBS do GPS." if gid else "."), True))
        fl = self.p.get("flapes")
        if fl and s.get("flap") is not None:
            graus = self.flap_graus(s)
            itens.append(("flapes", None, graus <= fl["decolagem_max"] + 1,
                          f"Último passo, flapes. Para a decolagem, de zero a {fl['decolagem_max']} graus.",
                          f"Flapes em {graus:.0f} graus, correto para a decolagem.",
                          f"Flapes em {graus:.0f} graus. Para a decolagem, use de zero a {fl['decolagem_max']} graus.", True))
        return itens

    def check_inicial(self, s, t):
        if not self.avancado or not self.vor or "inicio" not in self.feito:
            return
        d_ap = dist_nm(s["lat"], s["lon"], self.ap["lat"], self.ap["lon"])
        self.uma_vez("status", self.status(s, d_ap))
        self.uma_vez("check", "Check inicial, passo a passo. Eu digo o ajuste, você faz, e eu confiro logo em seguida. "
                              "O painel usa a bússola magnética como referência de proa.")
        itens = self.itens_check(s)
        if self.check_ok:
            # depois de liberado, continua conferindo até a decolagem: se algo mudar, reabre o item
            for chave, pre, ok, instr, msg_ok, corr, rever in itens:
                if rever and ok is False:
                    self.check_ok = False
                    self.feito.discard(f"{chave}_ok")
                    self.voz.falar(f"Atenção, o item {chave} mudou. {corr}")
                    return
            return
        estado = {c: ok for c, _, ok, *_ in itens}
        for chave, pre, ok, instr, msg_ok, corr, rever in itens:
            if f"{chave}_ok" in self.feito or ok is None:
                continue
            if pre and not estado.get(pre, True) and f"{pre}_ok" not in self.feito:
                return  # espera o passo anterior
            if f"{chave}_instr" not in self.feito:
                self.uma_vez(f"{chave}_instr", instr)
                self.ultimo["check_lembrete"] = t
                return
            if ok:
                self.feito.add(f"{chave}_ok")
                self.voz.falar(msg_ok)
                return
            self.aviso("check_lembrete", corr, t, 30)
            return
        # tudo feito: confere de novo se ainda está consistente
        for chave, pre, ok, instr, msg_ok, corr, rever in itens:
            if rever and ok is False:
                self.feito.discard(f"{chave}_ok")
                self.voz.falar(f"Atenção, o item {chave} mudou. {corr}")
                return
        self.check_ok = True
        pista = self.na_pista(s)
        if pista:
            self.voz.falar("Check inicial completo e consistente. Bom trabalho. Você já está na pista: "
                           "solte o freio de estacionamento, mantenha os freios e pare alinhado para o briefing.")
        else:
            self.voz.falar("Check inicial completo e consistente. Bom trabalho. Solte o freio de estacionamento "
                           "e taxie para a cabeceira em uso. Alinhe e pare para o briefing de decolagem.")

    def pendencias(self, s):
        for chave, pre, ok, instr, msg_ok, corr, rever in self.itens_check(s):
            if ok is False:
                return corr
        return "Check inicial completo."

    def fase_decolagem(self, s, t, chao, d_ap, magvar):
        p = self.p
        self.ias_max_corrida = max(self.ias_max_corrida, s["ias"])
        if chao and s["ias"] >= p["vr"]:
            ref = p.get("decolagem_ref") if self.avancado else None
            self.uma_vez("rodar", f"Rodar. Puxe suave até cerca de {ref['pitch_rotacao']} graus de nariz para cima."
                         if ref else "Rodar.", True)
        if chao and self.ias_max_corrida > 40 and s["ias"] < self.ias_max_corrida - 15:
            self.voz.falar("Decolagem abortada. Manete atrás, mantenha a reta, freios.", True)
            self.fase = "SOLO"
            self.feito.discard("rodar")
            return
        if not chao and s["agl"] > 30:
            self.t_decolagem = self.t_decolagem or t
            self.fase = "SUBIDA"

    def fase_subida(self, s, t, chao, d_ap, magvar):
        p = self.p
        if s["vs"] > 300 and s["agl"] > 50:
            self.uma_vez("positivo", "Razão positiva." + (" Trem em cima." if p["retratil"] else
                                                          f" Acelere para {p['v_subida']} nós."), True)
        if s["agl"] > p["flap_up_agl"]:
            self.uma_vez("pos_dec", "Após a decolagem: " + p["apos_decolagem"] + ".")
        if s["agl"] > 1000:
            self.uma_vez("mil", f"Mil pés acima do terreno. Siga para KIBOG e suba para {self.alt_txt(self.cruz)}.")
        if s["agl"] > 700 and s["alt"] < self.cruz - 300:
            dv = s["ias"] - p["v_subida"]
            self.monitorar("vsub", faixa(dv, 12, 6), t,
                           f"Velocidade {s['ias']:.0f} nós, alvo de subida {p['v_subida']} nós. "
                           + ("Levante um pouco o nariz." if dv > 0 else "Baixe um pouco o nariz."),
                           f"Velocidade {s['ias']:.0f} nós, correta. Mantenha essa atitude.", 50, 8)
            if "vsub" not in self.erro:
                self.aviso("sub_ok", f"Subida estável: {s['ias']:.0f} nós, {s['vs']:.0f} pés por minuto, "
                                     f"passando {s['alt']:.0f} pés. Mantenha.", t, 150)
        if self.cruz > self.ta and s["alt"] > self.ta:
            self.uma_vez("ta", "Altitude de transição. Altímetro em padrão, mil e treze hectopascais, dois nove nove dois.")
        if s["alt"] > self.cruz - 1000:
            self.uma_vez("mil_para", f"Mil pés para {self.alt_txt(self.cruz)}.")
        if abs(s["alt"] - self.cruz) < 200 and abs(s["vs"]) < 400:
            self.fase = "CRUZEIRO"
            self.t_cruzeiro = t
            self.ultimo["cruz_ok"] = t
            self.voz.falar(f"Nivelado em {self.alt_txt(self.cruz)}. Checklist de cruzeiro: {p['cruzeiro']}. "
                           f"Velocidade de referência {p['v_cruzeiro']} nós indicados.")
        self.navegar(s, magvar, t)
        self.checar_tod(s, t)

    def fase_cruzeiro(self, s, t, chao, d_ap, magvar):
        dev = s["alt"] - self.cruz
        self.stats["desvio_alt"] = max(self.stats["desvio_alt"], abs(dev))
        self.monitorar("alt", faixa(dev, 120, 50), t,
                       f"Altitude {s['alt']:.0f} pés, {abs(dev):.0f} pés {'acima' if dev > 0 else 'abaixo'} do planejado. "
                       + (f"Desça para {self.cruz} pés: baixe levemente o nariz, cerca de 300 pés por minuto."
                          if dev > 0 else
                          f"Suba para {self.cruz} pés: levante levemente o nariz, cerca de 300 pés por minuto."),
                       f"Altitude {self.cruz} pés recuperada. Muito bem, mantenha.", 40)
        dv = s["ias"] - self.p["v_cruzeiro"]
        if t - (self.t_cruzeiro or t) > 60:
            self.monitorar("vcruz", faixa(dv, 12, 6), t,
                           f"Velocidade {s['ias']:.0f} nós, referência de cruzeiro {self.p['v_cruzeiro']} nós. "
                           + (self.sugestao_rpm(s, dv)),
                           f"Velocidade {s['ias']:.0f} nós, dentro da referência. Mantenha.", 60, 10)
        if not (self.erro & {"alt", "vcruz", "rota", "trk"}):
            self.aviso("cruz_ok", f"Check de cruzeiro: altitude {self.alt_txt(self.cruz)}, correta. "
                                  f"Velocidade {s['ias']:.0f} nós. Na rota. Mantenha.", t, 180)
        if self.t_cruzeiro and t - self.t_cruzeiro > 600:
            self.uma_vez("comb", "Dez minutos de cruzeiro. Confira combustível, parâmetros do motor e a hora estimada de chegada.")
        self.navegar(s, magvar, t)
        self.checar_tod(s, t)

    def checar_tod(self, s, t):
        if self.i < 1 or self.t_decolagem is None or t - self.t_decolagem < 120:
            return
        rest = self.restante_nm(s)
        tod = self.tod_nm(s["alt"])
        if rest <= tod + 2:
            self.uma_vez("tod_aviso", "Duas milhas náuticas para o ponto de início de descida. Prepare o briefing de chegada.")
        if rest <= tod:
            razao = int(round(max(s["gs"], 60) * 5, -2))
            razao = min(razao, self.p["razao_descida"] + 500)
            self.fase = "DESCIDA"
            self.t_descida = t
            ref = self.p.get("motor_ref") if self.avancado else None
            if ref:
                self.voz.falar(f"Potência de descida: cerca de {ref['descida_rpm']} RPM. "
                               "Enriqueça a mistura aos poucos durante a descida.")
            self.voz.falar(f"Ponto de início de descida. {rest:.0f} milhas náuticas para Bacacheri. "
                           f"Desça para {self.alt_circuito} pés com cerca de {razao} pés por minuto, "
                           f"{self.p['v_descida']} nós. Checklist de descida: {self.p['descida']}.")

    def fase_descida(self, s, t, chao, d_ap, magvar):
        p = self.p
        alvo = self.alt_circuito
        if s["alt"] > alvo + 500 and t - self.t_descida > 60:
            rest = self.restante_nm(s)
            perfil = alvo + max(rest - 4 - p["margem_tod_nm"], 0) * 1000 / 3  # rampa 3:1
            desvio = s["alt"] - perfil
            necessario = int(round((s["alt"] - alvo) / max(rest - 3, 1) * max(s["gs"], 60) / 60, -2))
            if desvio > 400:
                self.monitorar("perfil", False, t,
                               f"Acima do perfil de descida: {desvio:.0f} pés alto. "
                               f"Aumente a razão para cerca de {necessario} pés por minuto.", "", 60, 10)
            elif desvio < -400:
                self.monitorar("perfil", False, t,
                               f"Abaixo do perfil de descida: {abs(desvio):.0f} pés baixo. "
                               f"Reduza a razão para cerca de {max(necessario, 300)} pés por minuto.", "", 60, 10)
            else:
                self.monitorar("perfil", True, t, "", f"De volta ao perfil de descida, {abs(s['vs']):.0f} pés por minuto. Muito bem, mantenha.")
                if "perfil" not in self.erro:
                    self.aviso("desc_ok", f"Descida no perfil: passando {s['alt']:.0f} pés, "
                                          f"{abs(s['vs']):.0f} pés por minuto, {s['ias']:.0f} nós. Mantenha.", t, 150)
        if s["vs"] < -(p["razao_descida"] + 1200):
            self.aviso("razao", f"Razão de descida excessiva, {abs(s['vs']):.0f} pés por minuto. "
                                f"Reduza para cerca de {p['razao_descida']} pés por minuto.", t, 30)
        if self.cruz > self.ta and s["alt"] < self.ta + 1000:
            self.uma_vez("tl", "Nível de transição. Ajuste o QNH de Bacacheri.")
        if s["alt"] < alvo + 200 and s["vs"] > -300:
            self.uma_vez("nivelar", f"Nivelado na altitude de circuito, {self.alt_circuito} pés. Correto, mantenha.")
        self.navegar(s, magvar, t)
        if d_ap < 10:
            self.fase = "APROXIMACAO"
            self.voz.falar(f"Dez milhas náuticas de Bacacheri. Checklist de aproximação: {p['aproximacao']}. "
                           f"Entre no circuito a {self.alt_circuito} pés, ou faça a aproximação RNAV carregada no GPS.")

    def fase_aproximacao(self, s, t, chao, d_ap, magvar):
        p = self.p
        if chao:
            self.fase = "POUSO"
            self.t_pouso = t
            vs = abs(self.vs_ar)
            self.stats["toque_fpm"] = vs
            nota = "suave" if vs < 200 else "firme" if vs < 400 else "duro" if vs < 600 else "muito duro, verifique a aeronave"
            longe = "" if d_ap < 1.5 else " Atenção: você pousou fora de Bacacheri!"
            self.voz.falar(f"Toque, {vs:.0f} pés por minuto, {nota}. Mantenha a reta e reduza.{longe}", True)
            return
        if d_ap > 6:
            self.navegar(s, magvar, t)
        if not self.avancado and s["agl"] < 300 and self.alinhamento_final(s, magvar) is None and d_ap < 3:
            self.aviso("alinh", f"Desalinhado com a pista: proa {digitos(round(s['proa']) % 360 or 360)} graus. Corrija para o eixo.", t, 20)
        if p["retratil"] and s["agl"] < 800 and d_ap < 4 and s["trem"] < 0.5 and s["vs"] < -200:
            self.aviso("trem", "Trem de pouso! Trem em cima!", t, 8)
        # arremetida
        if any(k in self.feito for k in ("c500", "c100")) and s["vs"] > 500 and s["agl"] > 150:
            self.stats["arremetidas"] += 1
            self.voz.falar("Arremetida: potência máxima, atitude de subida, flapes por etapas"
                           + (", positivo, trem em cima" if p["retratil"] else "")
                           + f". Suba para {self.alt_circuito} pés e refaça o circuito.", True)
            for k in ("c1000", "c500", "c100", "c50", "c30", "c10"):
                self.feito.discard(k)
            return
        if s["vs"] < -100 and d_ap < 5:
            for alt in (1000, 500, 100, 50, 30, 10):
                if s["agl"] <= alt and f"c{alt}" not in self.feito:
                    self.feito.add(f"c{alt}")
                    self.voz.falar(self.callout(alt, s), True)
                    break

    def alinhamento_final(self, s, magvar):
        for rid, tr in self.pistas_true.items():
            if abs((magnetico(tr, magvar) - s["proa"] + 180) % 360 - 180) < 20:
                return rid
        return None

    def callout(self, alt, s):
        p = self.p
        nomes = {1000: "Mil pés", 500: "Quinhentos pés", 100: "Cem pés", 50: "Cinquenta pés",
                 30: "Trinta pés", 10: "Dez pés"}
        txt = nomes[alt]
        if alt == 1000 and p["retratil"]:
            txt += ". Trem baixado, três verdes." if s["trem"] > 0.5 else ". Trem não está baixado!"
        if alt == 500:
            erros = []
            if not (p["vref"] - 5 <= s["ias"] <= p["v_aprox"] + 10):
                erros.append(f"velocidade {s['ias']:.0f} nós")
            if s["vs"] < -1000:
                erros.append("razão de descida alta")
            if p["retratil"] and s["trem"] < 0.5:
                erros.append("trem em cima")
            if s["flap"] < 0.3:
                erros.append("flapes")
            if erros:
                self.stats["nao_estabilizado"] += 1
                txt += ". Não estabilizado: " + ", ".join(erros) + ". Considere arremeter."
            else:
                txt += f", estabilizado, {s['ias']:.0f} nós. Muito bem."
        if alt == 50:
            txt += ". Reduza a potência."
        if alt == 10:
            txt += ". Arredonde."
        return txt

    def fase_pouso(self, s, t, chao, d_ap, magvar):
        p = self.p
        if not chao and s["agl"] > 50:  # toque e arremetida
            self.voz.falar("Toque e arremetida. Potência máxima, flapes por etapas, mantenha o circuito.", True)
            self.fase = "APROXIMACAO"
            for k in ("c1000", "c500", "c100", "c50", "c30", "c10", "taxi"):
                self.feito.discard(k)
            return
        if s["ias"] < 40:
            self.uma_vez("taxi", f"Velocidade de táxi. Livre a pista. Checklist após o pouso: {p['apos_pouso']}.")
        if s["gs"] < 1:
            self.parado_desde = self.parado_desde or t
            if t - self.parado_desde > 15:
                self.fase = "FIM"
                self.debrief(t)
        else:
            self.parado_desde = None

    def fase_fim(self, s, t, chao, d_ap, magvar):
        pass

    def debrief(self, t):
        st = self.stats
        dur = (self.t_pouso - self.t_decolagem) / 60 if self.t_pouso and self.t_decolagem else 0
        notas = []
        notas.append(f"Tempo de voo {dur:.0f} minutos.")
        notas.append(f"Fixos bloqueados: {min(self.i, len(self.fixos))} de {len(self.fixos)}.")
        da = st["desvio_alt"]
        notas.append(f"Maior desvio de altitude em cruzeiro {da:.0f} pés, "
                     + ("dentro da tolerância de cem pés." if da <= 100 else "acima da tolerância de cem pés."))
        notas.append(f"Inclinação máxima {st['incl_max']:.0f} graus.")
        notas.append(f"Maior desvio lateral da rota {num(st['xte_max'])} milhas náuticas"
                     + (f", com {st['vetoracoes']} vetorações." if st["vetoracoes"] else ", sem vetorações."))
        if st["toque_fpm"] is not None:
            notas.append(f"Toque com {st['toque_fpm']:.0f} pés por minuto.")
        if st["arremetidas"]:
            notas.append(f"Arremetidas: {st['arremetidas']}.")
        if st["nao_estabilizado"]:
            notas.append(f"Aproximações não estabilizadas: {st['nao_estabilizado']}.")
        texto = "Debriefing. " + " ".join(notas) + " Bom voo, corte o motor com o checklist de abandono."
        self.voz.falar(texto)
        os.makedirs(DEBRIEF_DIR, exist_ok=True)
        nome = datetime.datetime.now().strftime(f"%Y-%m-%d_%H%M_{self.p['fms']}.txt")
        with open(os.path.join(DEBRIEF_DIR, nome), "w", encoding="utf-8") as f:
            f.write(f"{self.p['nome']} - {datetime.datetime.now():%d/%m/%Y %H:%M}\n")
            f.write("\n".join(notas) + "\n")
        print(f"Debriefing salvo em outputs/debriefs/{nome}")


# --------------------------------------------------------------------------- comandos
def gerar_fms(perfis, rota, silencioso=False):
    os.makedirs(FMS_DIR, exist_ok=True)
    ap = rota["aerodromo"]
    for chave, p in perfis.items():
        linhas = ["I", "1100 Version", "CYCLE 2406", f"ADEP {ap['icao']}", f"ADES {ap['icao']}",
                  f"NUMENR {len(rota['fixos']) + 2}",
                  f"1 {ap['icao']} ADEP {ap['elev_ft']:.6f} {ap['lat']:.6f} {ap['lon']:.6f}"]
        for fx in rota["fixos"]:
            alt = p["cruzeiro_ft"] if fx["fase"] != "descida" else ap["elev_ft"] + p["circuito_agl"] + 1000
            linhas.append(f"11 {fx['id']} DRCT {alt:.6f} {fx['lat']:.6f} {fx['lon']:.6f}")
        linhas.append(f"1 {ap['icao']} ADES {ap['elev_ft']:.6f} {ap['lat']:.6f} {ap['lon']:.6f}")
        os.makedirs(FMS_REPO_DIR, exist_ok=True)
        for pasta in (FMS_DIR, FMS_REPO_DIR):
            with open(os.path.join(pasta, p["fms"] + ".fms"), "w", encoding="ascii", newline="\n") as f:
                f.write("\n".join(linhas) + "\n")
        if not silencioso:
            print(f"gravado: Output/FMS plans/{p['fms']}.fms")


def texto_falavel(md):
    out = []
    for ln in md.splitlines():
        s = ln.strip()
        if not s or s.startswith("|") or s.startswith("```") or s.startswith("<!--"):
            continue
        s = re.sub(r"^#+\s*", "", s)
        s = re.sub(r"^[-*]\s+", "", s)
        s = re.sub(r"^\d+\.\s+", "", s)
        s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
        s = s.replace("**", "").replace("`", "").replace("_", " ").replace(">", "")
        if s and s[-1] not in ".:!?;":
            s += "."
        out.append(s)
    return " ".join(out)


def aula(chave, perfis, rota, voz):
    p = perfis[chave]
    with open(os.path.join(BASE, "ground-school.pt-BR.md"), encoding="utf-8") as f:
        md = f.read()
    partes = re.split(r"\n(?=## )", md)
    secoes = []
    for parte in partes[1:]:
        titulo = parte.splitlines()[0][3:].strip()
        secoes.append((titulo, texto_falavel(parte.split("\n", 1)[1] if "\n" in parte else "")))
    ap = rota["aerodromo"]
    ta = ap["alt_transicao_ft"]
    legs = pernas(ap, rota["fixos"])
    total = sum(l["nm"] for l in legs)
    rota_txt = " ".join(f"De {l['de']} para {l['para']}, proa {digitos(l['proa'])} graus, {l['nm']:.0f} milhas náuticas."
                        for l in legs).replace("SBBI", "Bacacheri")
    tempo = total / (p["v_cruzeiro"] * 1.15) * 60
    perfil_txt = (f"Aeronave do dia: {p['nome']}. Voo {p['regra']}, cruzeiro em {alt_falada(p['cruzeiro_ft'], ta)}. "
                  f"Rotação {p['vr']} nós. Subida {p['v_subida']} nós. Cruzeiro {p['v_cruzeiro']} nós indicados. "
                  f"Descida {p['v_descida']} nós com cerca de {p['razao_descida']} pés por minuto. "
                  f"Aproximação {p['v_aprox']} nós e Vref {p['vref']} nós. Planeio, ou velocidade de referência em pane, "
                  f"{p['v_planeio']} nós. Velocidade máxima {p['v_max']} nós. "
                  f"Circuito a {ap['elev_ft'] + p['circuito_agl']} pés. "
                  f"A rota tem {total:.0f} milhas náuticas, cerca de {tempo:.0f} minutos de voo. {rota_txt} "
                  f"Briefing de decolagem: {p['briefing']}")
    secoes.append((f"Perfil {p['nome']} e navegação", perfil_txt))
    interativo = sys.stdin.isatty()
    k = 0
    while k < len(secoes):
        titulo, txt = secoes[k]
        print(f"\n=== {k + 1}/{len(secoes)} {titulo} ===")
        voz.falar(f"{titulo}. {txt}")
        voz.esperar()
        if interativo:
            r = input("[Enter] próxima  [r] repetir  [v] voltar  [q] sair > ").strip().lower()
            if r == "q":
                break
            if r == "r":
                continue
            if r == "v":
                k = max(0, k - 1)
                continue
        k += 1
    voz.falar("Fim do ground school. Bom voo.")
    voz.esperar()


def voar(chave, perfis, rota, voz, host):
    fonte = FonteXPlane(host)
    inst = Instrutor(perfis[chave], rota, voz)
    print(f"Instrutor ativo: {perfis[chave]['nome']}. Ctrl+C para encerrar.")
    try:
        while True:
            s = fonte.ler()
            if s:
                inst.update(s)
    except KeyboardInterrupt:
        print("\nEncerrado.")
    finally:
        fonte.fechar()
        voz.esperar()


def demo(chave, perfis, rota, voz):
    """Voo sintético rápido para testar a lógica sem o X-Plane."""
    p = perfis[chave]
    ap = rota["aerodromo"]
    inst = Instrutor(p, rota, voz)
    tsim = [0.0]
    voz.relogio = lambda: f"T+{int(tsim[0] // 60):02d}:{int(tsim[0] % 60):02d}"
    r18, r36 = ap["pistas"]
    lat, lon = r18["lat"], r18["lon"]
    proa_true = rumo(r18["lat"], r18["lon"], r36["lat"], r36["lon"])
    alt, ias, vs, chao, trem, flap = ap["elev_ft"], 0.0, 0.0, 1, 1, 0.3
    alvos = rota["fixos"] + [dict(id="SBBI", lat=ap["lat"], lon=ap["lon"])]
    k = 0
    dt = 1.0
    base_ft = float(os.environ.get("DEMO_NUVEM_BASE", 0))
    nuvens = dict(nuv_cob0=75 if base_ft else 0, nuv_base0=base_ft / 3.28084, nuv_topo0=(base_ft + 2000) / 3.28084)
    estado_mist = {"t0": None}

    def motor_demo(t, inst, chao, d_ap, alt, p):
        """Piloto sintético: potência por fase, empobrece a mistura no cruzeiro, flapes por etapa."""
        f = inst.fase
        if f in ("SOLO", "DECOLAGEM"):
            r, man, mist, fl = (2300 if t > 70 else 1000), (1 if t > 70 else 0.1), 0.85, 0.0
        elif f == "SUBIDA":
            r, man, mist, fl = 2450, 1, 0.85, 0.0
        elif f == "CRUZEIRO":
            estado_mist["t0"] = estado_mist["t0"] or t
            dtc = t - estado_mist["t0"]
            mist = (1.0 if dtc < 150 else max(0.70, 1.0 - (dtc - 150) * 0.006) if dtc < 260
                    else 0.72 if dtc < 560 else 0.86)  # fica no pico ~5 min, depois enriquece ~50 °F
            r, man, fl = 2400, 0.75, 0.0
        elif f == "DESCIDA" or (f == "APROXIMACAO" and d_ap >= 4):
            r, man, mist, fl = 2000, 0.5, 0.9, 0.0
        else:
            r, man, mist = 1500, 0.3, 1.0
            fl = 1.0 if d_ap < 1.5 else 0.667 if d_ap < 2.5 else 0.333 if d_ap < 4 else 0.0
        egt = 1450 - 2500 * (mist - 0.72) ** 2
        return dict(rpm=r, manete=man, mistura=mist, egt=egt, flap=fl)
    for passo in range(4 * 3600):
        t = passo * dt
        tsim[0] = t
        d_ap = dist_nm(lat, lon, ap["lat"], ap["lon"])
        if chao and inst.fase in ("SOLO", "DECOLAGEM"):
            if t > 70:
                ias += 3
            if ias > p["vr"] + 5:
                chao = 0
        elif not chao:
            if k < len(alvos) and dist_nm(lat, lon, alvos[k]["lat"], alvos[k]["lon"]) < 0.5:
                k += 1
            alvo = alvos[min(k, len(alvos) - 1)]
            proa_true = rumo(lat, lon, alvo["lat"], alvo["lon"])
            if 1300 < t < 1420:  # desvio lateral proposital para testar a vetoração
                proa_true += 45
            if inst.fase in ("APROXIMACAO",) and (d_ap < 6 or estado_mist.get("final")):
                trem, flap = 1, 1
                ias = p["vref"] + 5
                inst.magvar = MAGVAR_PADRAO
                ao_longo, lat_m, _, _ = inst.geometria("18", dict(lat=lat, lon=lon, proa=0))
                r18_true = rumo(r18["lat"], r18["lon"], r36["lat"], r36["lon"])
                entrada_lat = r18["lat"] - 3 / 60 * math.cos(math.radians(r18_true))
                entrada_lon = r18["lon"] - 3 / 60 * math.sin(math.radians(r18_true)) / math.cos(math.radians(r18["lat"]))
                if dist_nm(lat, lon, entrada_lat, entrada_lon) < 0.4:
                    estado_mist["final"] = True
                if not estado_mist.get("final"):  # vai para a final de 3 NM da 18
                    proa_true = rumo(lat, lon, entrada_lat, entrada_lon)
                else:
                    proa_true = r18_true + max(-30, min(30, lat_m / 10))  # corrige para o eixo
                d_mira = max((306 + 150 - ao_longo) / 1852, 0)
                glide = ap["elev_ft"] + d_mira * 318 if estado_mist.get("final") else inst.alt_circuito
                vs = max(-1500, min(-150, (glide - alt) * 6)) if estado_mist.get("final") else \
                    max(-500, min(500, (glide - alt) * 3))
                if alt - ap["elev_ft"] < 60:
                    vs = max(vs, -180)  # arredondamento
                if alt - ap["elev_ft"] < 5:
                    chao, vs, alt = 1, -150, ap["elev_ft"]
            elif inst.fase in ("DESCIDA", "APROXIMACAO"):
                trem, flap = 0, 0
                ias = p["v_descida"]
                vs = -p["razao_descida"] if alt > inst.alt_circuito + 50 else 0
            elif alt < p["cruzeiro_ft"] - 30:
                trem, flap = 0, 0
                ias, vs = p["v_subida"], 1200 if p["v_subida"] < 200 else 2500
            else:
                ias, vs, alt = p["v_cruzeiro"], 0, p["cruzeiro_ft"] + (250 if 1700 < t < 1760 else 0)
            alt += vs / 60 * dt
        else:
            ias = max(0, ias - 4)
            vs = 0
        gs = ias * (1 + alt / 1000 * 0.02)
        dist = gs / 3600 * dt
        if dist > 0:
            lat += dist / 60 * math.cos(math.radians(proa_true))
            lon += dist / 60 * math.sin(math.radians(proa_true)) / math.cos(math.radians(lat))
        s = dict(t=t, lat=lat, lon=lon, alt=alt, agl=0 if chao else max(alt - ap["elev_ft"], 1), ias=ias, vs=vs, gs=gs,
                 chao=chao, proa=magnetico(proa_true, MAGVAR_PADRAO) % 360, magvar=-MAGVAR_PADRAO, incl=0,
                 trem=trem, pausa=0, trk=magnetico(proa_true, MAGVAR_PADRAO) % 360,
                 nav1=11170 if t < 40 else 11650, obs=0 if t < 50 else inst.radial_dme(ap["lat"], ap["lon"])[0],
                 cdi=0, tofrom=2, qnh_pa=101800, baro=29.92 if t < 10 else 101800 / 3386.39,
                 motor=0 if t < 15 else 1, bussola=magnetico(proa_true, MAGVAR_PADRAO) % 360,
                 dg=(magnetico(proa_true, MAGVAR_PADRAO) + (25 if t < 25 else 0)) % 360,
                 ah_roll=8 if t < 30 else 0, ah_pitch=1, slip=0, vvi=vs, asi=ias,
                 arfagem=8 if (not chao and inst.fase == "SUBIDA") else 0,
                 vento_dir=230, vento_kt=14, vis_sm=10, freio=1 if 2 < t < 62 else 0, bateria=1 if t > 4 else 0,
                 avionicos=1 if t > 18 else 0, gps_id="KIBOG" if t > 56 else "", **nuvens, **motor_demo(t, inst, chao, d_ap, alt, p))
        inst.update(s)
        if os.environ.get("DEMO_DEBUG") and inst.fase == "APROXIMACAO" and int(t) % 20 == 0:
            g = inst.geometria("18", s)
            print(f"   dbg t={t:.0f} d_ap={d_ap:.2f} final={estado_mist.get('final')} ao_longo={g[0]:.0f} lat={g[1]:.0f} "
                  f"agl={s['agl']:.0f} proa={s['proa']:.0f}")
        if inst.fase == "FIM":
            break
    voz.esperar()
    return inst


def menu(perfis):
    chaves = list(perfis)
    print("Instrução de voo - SBBI\n")
    for n, c in enumerate(chaves, 1):
        print(f"  {n}. {perfis[c]['nome']}")
    a = chaves[int(input("\nAeronave (número): ")) - 1]
    print("\n  1. Ground school narrada\n  2. Voar com o instrutor\n  3. Ground school e depois voar")
    m = input("\nOpção: ").strip()
    return a, m


def main():
    perfis, rota = carregar()
    ap = argparse.ArgumentParser(description="Instrutor de voo pt-BR para X-Plane 12")
    ap.add_argument("comando", nargs="?", choices=["aula", "voar", "gerar", "demo"])
    ap.add_argument("aeronave", nargs="?", choices=list(perfis))
    ap.add_argument("--voz", default=VOZ_PADRAO)
    ap.add_argument("--taxa", type=int, default=TAXA_PADRAO, help="palavras por minuto (padrão 210)")
    ap.add_argument("--mudo", action="store_true", help="só texto, sem voz")
    ap.add_argument("--host", default="127.0.0.1", help="IP do Mac que roda o X-Plane")
    a = ap.parse_args()
    voz = Voz(a.voz, a.taxa, a.mudo)
    gerar_fms(perfis, rota, silencioso=a.comando != "gerar")
    if a.comando == "gerar":
        return
    if a.comando is None:
        aeronave, m = menu(perfis)
        if m in ("1", "3"):
            aula(aeronave, perfis, rota, voz)
        if m in ("2", "3"):
            voar(aeronave, perfis, rota, voz, a.host)
        return
    if not a.aeronave:
        ap.error("informe a aeronave: " + ", ".join(perfis))
    {"aula": lambda: aula(a.aeronave, perfis, rota, voz),
     "voar": lambda: voar(a.aeronave, perfis, rota, voz, a.host),
     "demo": lambda: demo(a.aeronave, perfis, rota, voz)}[a.comando]()


if __name__ == "__main__":
    main()
