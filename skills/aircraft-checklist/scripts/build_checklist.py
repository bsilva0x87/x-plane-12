#!/usr/bin/env python3
"""Render an aircraft checklist JSON into a black & white monospace PDF for AviTab.

Usage:
  python3 build_checklist.py <aircraft.json> [--out-dir DIR] [--html-only] [--preview DIR]

- Reads the checklist data (schema: see references/data-schema.md).
- Builds an HTML page styled by assets/checklist.css (A5 portrait, SF Mono / Menlo).
- Prints it to PDF with headless Google Chrome (no extra Python packages needed).
- Default --out-dir is X-Plane 12's AviTab charts folder.
- --preview DIR also writes PNG pages via pdftoppm (if installed) for visual review.
"""
import argparse, html, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
ASSETS = SKILL / "assets"
DEFAULT_XP = Path.home() / "Library/Application Support/Steam/steamapps/common/X-Plane 12"
CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
]
FONT_DIRS = [Path.home() / "Library/Fonts", Path("/Library/Fonts"),
             Path("/System/Applications/Utilities/Terminal.app/Contents/Resources/Fonts")]
SF_MONO = {  # (weight, style): file
    (400, "normal"): "SFMono-Regular.otf", (400, "italic"): "SFMono-RegularItalic.otf",
    (500, "normal"): "SFMono-Medium.otf", (500, "italic"): "SFMono-MediumItalic.otf",
    (700, "normal"): "SFMono-Bold.otf", (700, "italic"): "SFMono-BoldItalic.otf",
    (800, "normal"): "SFMono-Heavy.otf", (800, "italic"): "SFMono-HeavyItalic.otf",
}

e = lambda s: html.escape(str(s), quote=True)


def font_faces():
    rules = []
    for (w, st), name in SF_MONO.items():
        for d in FONT_DIRS:
            p = d / name
            if p.exists():
                rules.append(f"@font-face{{font-family:'CL Mono';font-weight:{w};font-style:{st};"
                             f"src:url('{p.as_uri()}');}}")
                break
    return "\n".join(rules)


def find_logo(name):
    """Logo lives in the repo at resources/branding/; skill assets/ is a fallback."""
    for p in (Path(__file__).resolve().parents[3] / "resources" / "branding" / name, ASSETS / name):
        if p.exists():
            return p
    return ASSETS / name


def default_out_dir():
    """Repo outputs/checklists when the skill lives in the PP-A repo, else AviTab charts, else ~/Documents."""
    if os.environ.get("CHECKLIST_OUT_DIR"):
        return Path(os.environ["CHECKLIST_OUT_DIR"]).expanduser()
    repo_out = Path(__file__).resolve().parents[3] / "outputs" / "checklists"
    if repo_out.is_dir():
        return repo_out
    xp = Path(os.environ.get("XPLANE_ROOT", DEFAULT_XP))
    avitab = xp / "Resources/plugins/AviTab"
    if avitab.is_dir():
        return avitab / "charts"
    return Path.home() / "Documents/X-Plane Checklists"


def render_item(it, n):
    if "note" in it:
        return f'<div class="note"><span class="tag">NOTA</span> {e(it["note"])}</div>'
    if "xp" in it and "c" not in it:
        return f'<div class="note xp"><span class="tag">XP12</span> {e(it["xp"])}</div>'
    if "sub" in it:
        return f'<div class="sub">{e(it["sub"])}</div>'
    if "warn" in it:
        return f'<div class="warn">{e(it["warn"])}</div>'
    cls = "item mem" if it.get("memory") else "item"
    row = (f'<div class="{cls}"><span class="n">{n}</span>'
           f'<span class="c">{e(it["c"])}</span><span class="dots"></span>'
           f'<span class="r">{e(it["r"])}</span></div>')
    if it.get("xp"):
        row += f'<div class="note xp indent"><span class="tag">XP12</span> {e(it["xp"])}</div>'
    if it.get("hw"):
        row += f'<div class="note hw indent"><span class="tag">YOKE</span> {e(it["hw"])}</div>'
    return row


def render_section(sec):
    kind = sec.get("kind", "normal")
    out = [f'<section class="sec {kind}{" brk" if sec.get("page_break") else ""}">',
           f'<h2><span class="num">{e(sec.get("num", ""))}</span>{e(sec["title"])}'
           + (f'<span class="phase">{e(sec["phase"])}</span>' if sec.get("phase") else "") + "</h2>"]
    n = 0
    for it in sec.get("items", []):
        if "c" in it:
            n += 1
        out.append(render_item(it, n))
    if sec.get("end"):
        out.append(f'<div class="end">— {e(sec["end"])} —</div>')
    out.append("</section>")
    return "\n".join(out)


def render_table(tbl):
    rows = "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in tbl["rows"])
    head = "".join(f"<th>{e(h)}</th>" for h in tbl.get("header", []))
    return (f'<section class="sec table{" brk" if tbl.get("page_break") else ""}">'
            f'<h2><span class="num">{e(tbl.get("num", ""))}</span>{e(tbl["title"])}</h2>'
            f'<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>'
            + "".join(f'<div class="note"><span class="tag">NOTA</span> {e(n)}</div>' for n in tbl.get("notes", []))
            + "</section>")


def build_html(d):
    css = (ASSETS / "checklist.css").read_text()
    logo = find_logo(d.get("logo", "logo-aeroclube-pr.png"))
    footer_left = f'{d["organization"]} · {d["short"]} · {d["revision"]}'
    css = css.replace("__FOOTER_LEFT__", footer_left.replace('"', "'"))
    toc = "".join(f'<li><span class="num">{e(s.get("num", ""))}</span>{e(s["title"])}</li>'
                  for s in d["blocks"] if s.get("toc", True))
    cover = f"""
<header class="cover">
  <img class="logo" src="{logo.as_uri()}" alt="">
  {'' if d.get("logo_has_name") else f'<div class="org">{e(d["organization"])}</div>'}
  <div class="rule"></div>
  <h1>{e(d["title"])}</h1>
  <div class="subtitle">{e(d["subtitle"])}</div>
  <div class="meta">
    <div><b>SIMULADOR</b> {e(d["sim"])}</div>
    <div><b>VARIANTE</b> {e(d["variant"])}</div>
    <div><b>REVISÃO</b> {e(d["revision"])}</div>
  </div>
  <ol class="toc">{toc}</ol>
  <div class="disclaimer">{e(d["disclaimer"])}</div>
  <div class="sources"><b>FONTES</b> {"; ".join(e(s) for s in d.get("sources", []))}</div>
</header>"""
    body = [cover]
    for b in d["blocks"]:
        body.append(render_table(b) if b.get("type") == "table" else render_section(b))
    return f"""<!doctype html><html lang="{e(d.get('lang', 'pt-BR'))}"><head><meta charset="utf-8">
<title>{e(d["title"])} — {e(d["subtitle"])}</title>
<style>{font_faces()}
{css}</style></head><body>{''.join(body)}</body></html>"""


def find_chrome():
    for c in CHROME_CANDIDATES:
        if Path(c).exists():
            return c
    for name in ("google-chrome", "chromium", "chromium-browser"):
        if shutil.which(name):
            return shutil.which(name)
    sys.exit("Chrome/Chromium not found: needed to print the PDF.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out-dir", type=Path, default=None)
    ap.add_argument("--html-only", action="store_true")
    ap.add_argument("--preview", type=Path, default=None)
    a = ap.parse_args()
    d = json.loads(Path(a.data).read_text())
    out_dir = a.out_dir or default_out_dir()
    out_dir.mkdir(parents=True, exist_ok=True)
    pdf = out_dir / d["output_name"]
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "checklist.html"
        page.write_text(build_html(d))
        if a.html_only:
            dst = out_dir / (Path(d["output_name"]).stem + ".html")
            shutil.copy(page, dst); print(dst); return
        subprocess.run([find_chrome(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        "--allow-file-access-from-files", f"--user-data-dir={tmp}/profile",
                        f"--print-to-pdf={pdf}", page.as_uri()],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    print(pdf)
    if a.preview and shutil.which("pdftoppm"):
        a.preview.mkdir(parents=True, exist_ok=True)
        subprocess.run(["pdftoppm", "-png", "-r", "70", str(pdf), str(a.preview / "page")], check=True)
        print(a.preview)


if __name__ == "__main__":
    main()
