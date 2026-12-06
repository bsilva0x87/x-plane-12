"""Piper speech server (runs on the voice/.venv Python).

Usage: piper_server.py <modelo.onnx> [length_scale]
Reads one sentence per stdin line, synthesizes it, plays it with afplay and answers "ok".
The model loads once, so each sentence starts with low latency.
"""
import os
import subprocess
import sys
import tempfile
import wave

from piper_tts import PiperVoice, SynthesisConfig

modelo = sys.argv[1]
escala = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
voz = PiperVoice.load(modelo)
cfg = SynthesisConfig(length_scale=escala, sentence_silence=0.3)  # short pause between sentences
wav = os.path.join(tempfile.gettempdir(), f"instrutor_piper_{os.getpid()}.wav")
print("pronto", flush=True)

for linha in sys.stdin:
    texto = linha.strip()
    if texto:
        try:
            with wave.open(wav, "wb") as w:
                voz.synthesize_wav(texto, w, syn_config=cfg)
            subprocess.run(["afplay", wav], check=False)
        except Exception as e:  # never crash the instructor because of the voice
            print(f"erro {e}", file=sys.stderr, flush=True)
    print("ok", flush=True)
