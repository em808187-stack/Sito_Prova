#!/usr/bin/env python3
"""Genera brand-guidelines.html e brand-guidelines.pdf da brand-guidelines.json.

Uso:  python3 brand/build_pdf.py
Richiede Google Chrome installato (usato in modalità headless per stampare il PDF).
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

data = json.loads((HERE / "brand-guidelines.json").read_text())
B, LOGO, C, T, UI, V = (data[k] for k in ("brand", "logo", "colors", "typography", "ui", "voice_and_tone"))
e = html.escape


def logo_svg(height_mm, color):
    svg = (HERE / LOGO["files"]["wordmark"]).read_text()
    svg = re.sub(r'class="[^"]*"', "", svg, count=1)
    return svg.replace("<svg ", f'<svg style="height:{height_mm}mm;width:auto;color:{color};display:block" ', 1)


def page(content, cls="", num=None, title=None):
    head = ""
    if title:
        head = (f'<div class="phead"><span>{e(title)}</span>'
                f'<span>Tremendis · Brand guidelines</span></div>')
    foot = f'<div class="pnum">{num:02d}</div>' if num else ""
    return f'<section class="page {cls}">{head}{content}{foot}</section>'


def swatch(c, big=False):
    light = c["hex"].upper() in ("#DFE9F8", "#E5EAF2", "#F2F5F9")
    fg = "#101B2B" if light else "#DFE9F8"
    border = "border:1px solid #E5EAF2;" if light else ""
    return (f'<div class="sw {"big" if big else ""}" style="background:{c["hex"]};color:{fg};{border}">'
            f'<div class="swn">{e(c["name"])}</div>'
            f'<div class="swv">{c["hex"]}<br>RGB {" ".join(map(str, c["rgb"]))}<br>--{c["token"]}</div></div>'
            f'<p class="swr">{e(c["role"])}</p>')


pages = []

# 1 — Copertina
pages.append(page(f"""
<div class="grid-bg"></div><div class="glow"></div>
<div class="cover">
  {logo_svg(14, "#DFE9F8")}
  <div>
    <div class="eyebrow">Brand guidelines · v{data["$schema_version"]}</div>
    <h1 class="d-xl">Identità visiva<br>e tono di voce</h1>
    <p class="lead">{e(B["tagline"])}. Regole per logo, colori, tipografia, interfacce e scrittura.</p>
  </div>
  <div class="cover-foot"><span>{e(B["domain"])}</span><span>Dicembre 2026</span></div>
</div>""", "dark cover-page"))

# 2 — Il brand
pillars = "".join(f'<div class="card"><h3 class="d-s">{e(p["name"])}</h3><p>{e(p["description"])}</p></div>' for p in B["pillars"])
method = "".join(f'<div class="step"><div class="stepn">0{s["step"]}</div><h4>{e(s["name"])}</h4><p>{e(s["description"])}</p></div>' for s in B["method"])
pages.append(page(f"""
<div class="eyebrow">01 — Il brand</div>
<h2 class="d-l">Non vendiamo tool.</h2>
<p class="lead narrow">{e(B["positioning"])}</p>
<div class="two">
  <div><h5>Missione</h5><p>{e(B["mission"])}</p></div>
  <div><h5>Pubblico</h5><p>{e(B["audience"])}</p></div>
</div>
<h5>Pilastri</h5><div class="three">{pillars}</div>
<h5>Metodo</h5><div class="four">{method}</div>
""", "dark", 2, "Il brand"))

# 3 — Logo
cw = "".join(f'<div class="cw" style="background:{w["background"]};{"border:1px solid #E5EAF2;" if w["background"]=="#F2F5F9" else ""}">'
             f'{logo_svg(9, w["logo"])}<span style="color:{w["logo"]}">{e(w["name"])}</span></div>' for w in LOGO["approved_colorways"])
donts = "".join(f"<li>{e(d)}</li>" for d in LOGO["dont"])
icon = (HERE / LOGO["files"]["app_icon"]).read_text().replace("<svg ", '<svg style="width:26mm;height:26mm;display:block" ', 1)
pages.append(page(f"""
<div class="eyebrow">02 — Logo</div>
<h2 class="d-l">Il logo</h2>
<p class="narrow">{e(LOGO["description"])} Proporzioni {e(LOGO["aspect_ratio"])}.</p>
<div class="cws">{cw}</div>
<div class="three">
  <div><h5>Spazio di rispetto</h5>
    <div class="clear"><div class="clear-inner">{logo_svg(9, "#101B2B")}</div></div>
    <p class="small">{e(LOGO["clear_space"])}</p></div>
  <div><h5>Dimensioni minime</h5>
    <p class="big-num">{LOGO["min_size"]["digital_px_height"]} px</p><p class="small">altezza minima in digitale</p>
    <p class="big-num">{LOGO["min_size"]["print_mm_height"]} mm</p><p class="small">altezza minima in stampa</p></div>
  <div><h5>Icona app / favicon</h5>{icon}
    <p class="small">Simbolo Ice su Navy, raggio angoli {e(LOGO["app_icon"]["corner_radius"])}.</p></div>
</div>
<h5>Da evitare</h5><ul class="donts">{donts}</ul>
""", "light", 3, "Logo"))

# 4 — Colori
prim = "".join(f"<div>{swatch(c, True)}</div>" for c in C["primary"])
sec = "".join(f"<div>{swatch(c)}</div>" for c in C["secondary"] + C["neutrals_light"])
ratio = C["usage_ratio"]
pages.append(page(f"""
<div class="eyebrow">03 — Colore</div>
<h2 class="d-l">Palette</h2>
<p class="narrow">Un sistema monocromatico blu-notte: profondità e calma, con l'Ice come unica luce. Nessun colore d'accento saturo.</p>
<div class="two">{prim}</div>
<div class="seven">{sec}</div>
<h5>Proporzioni d'uso</h5>
<div class="ratio"><div style="flex:70;background:#101B2B;color:#DFE9F8">Navy e scuri · {ratio["navy_and_darks"]}</div>
<div style="flex:20;background:#DFE9F8;color:#101B2B">Ice e chiari · {ratio["ice_and_light_neutrals"]}</div>
<div style="flex:10;background:#6D84A3;color:#010100">{ratio["slate_steel_mist"]}</div></div>
""", "light", 4, "Colore"))

# 5 — Gradienti e accessibilità
grads = "".join(f'<div class="grad" style="background:{g["css"]}, {"#3A4D66" if "radial" in g["css"] else "#101B2B"}"><span>{e(g["name"])}</span></div>' for g in C["gradients"])
pats = "".join(f'<div class="grad" style="background-color:{"#101B2B" if "scuro" in p["name"] else "#F2F5F9"};background-image:{p["css"]};background-size:6mm 6mm;{"border:1px solid #E5EAF2;" if "chiaro" in p["name"] else ""}"><span style="color:{"#DFE9F8" if "scuro" in p["name"] else "#101B2B"}">{e(p["name"])}</span></div>' for p in C["patterns"])
rows = "".join(f'<tr><td><span class="pair" style="background:{a["background"]};color:{a["foreground"]}">Aa</span></td>'
               f'<td>{a["foreground"]} su {a["background"]}</td><td>{a["ratio"]}:1</td><td>{e(a["level"])}</td></tr>' for a in C["accessibility_wcag"])
pages.append(page(f"""
<div class="eyebrow">03 — Colore</div>
<h2 class="d-l">Gradienti e texture</h2>
<div class="three">{grads}</div>
<div class="two">{pats}</div>
<h5>Contrasto (WCAG 2.1)</h5>
<table class="tbl"><thead><tr><th></th><th>Combinazione</th><th>Rapporto</th><th>Uso consentito</th></tr></thead><tbody>{rows}</tbody></table>
""", "light", 5, "Colore"))

# 6 — Tipografia
fam = T["families"]
scale = "".join(
    f'<tr><td class="spec">{e(s["token"])}<br><span>{s["size_px"]}px · {s["weight"]}</span></td>'
    f'<td><span style="font-family:{"Instrument Serif" if "Serif" in s["family"] else "Inter"};'
    f'font-size:{min(s["size_px"], 52) * 0.5:.1f}pt;font-weight:{s["weight"]};line-height:1.05;'
    f'letter-spacing:{s.get("letter_spacing_em", 0)}em">{e(s["role"])}</span></td></tr>'
    for s in T["scale"])
rules = "".join(f"<li>{e(r)}</li>" for r in T["rules"])
pages.append(page(f"""
<div class="eyebrow">04 — Tipografia</div>
<h2 class="d-l">Due voci, un sistema</h2>
<div class="two">
  <div class="fam dark-card"><div class="spec">Display · {e(fam["display"]["source"])}</div>
    <div style="font-family:'Instrument Serif';font-size:34pt;line-height:1">Instrument Serif</div>
    <div style="font-family:'Instrument Serif';font-size:18pt">Aa Bb Cc 0123 «AI-first»</div>
    <p class="small">{e(fam["display"]["usage"])}</p></div>
  <div class="fam dark-card"><div class="spec">Testo · {e(fam["text"]["source"])}</div>
    <div style="font-family:Inter;font-size:28pt;line-height:1.15;font-weight:400">Inter</div>
    <div style="font-family:Inter;font-size:14pt"><span style="font-weight:400">Regular 400</span> · <span style="font-weight:500">Medium 500</span> · <span style="font-weight:700">Bold 700</span></div>
    <p class="small">{e(fam["text"]["usage"])}</p></div>
</div>
<h5>Scala tipografica (valori web)</h5>
<table class="tbl scale">{scale}</table>
<h5>Regole</h5><ul class="donts dots">{rules}</ul>
""", "light", 6, "Tipografia"))

# 7 — UI
btn = UI["buttons"]
pages.append(page(f"""
<div class="grid-bg"></div>
<div class="eyebrow">05 — Interfaccia</div>
<h2 class="d-l">Componenti e layout</h2>
<h5>Bottoni</h5>
<div class="btnrow">
  <span class="btn-p">{e(btn["primary"]["example"])}</span>
  <span class="btn-s">{e(btn["secondary"]["example"])}</span>
</div>
<div class="two">
  <p class="small"><b>Primario</b> — sfondo Ice, testo Navy, Inter 500, forma a pillola (raggio 9999px), padding orizzontale 24–32px. Una sola CTA primaria per vista.</p>
  <p class="small"><b>Secondario</b> — trasparente con bordo Slate 1px e testo Ice, stessa forma a pillola.</p>
</div>
<h5>Layout</h5>
<div class="two">
  <p class="small">Contenitore massimo <b>{UI["layout"]["max_width_px"]}px</b>; blocchi di testo tra <b>{UI["layout"]["text_max_width_px"][0]}</b> e <b>{UI["layout"]["text_max_width_px"][1]}px</b>. Header sticky Navy al 95% con blur.</p>
  <p class="small">Sezioni scure e chiare si alternano per dare ritmo; la griglia sottile fa da sfondo alle sezioni chiave.</p>
</div>
<h5>Illustrazione</h5>
<div class="diagram">
  <svg viewBox="0 0 600 150" style="width:100%;height:42mm">
    <g stroke="#3A4D66" stroke-width="1.2" fill="none">
      <path d="M40 30 H560"/><path d="M40 75 H560"/><path d="M40 120 H560" stroke-dasharray="3 4"/>
      <path d="M150 30 C150 55 230 50 230 75"/><path d="M330 30 C330 55 230 50 230 75"/>
      <path d="M230 75 C230 100 300 95 300 120"/><path d="M450 75 C450 100 300 95 300 120"/>
    </g>
    <g fill="#DFE9F8"><circle cx="150" cy="30" r="4"/><circle cx="330" cy="30" r="4"/><circle cx="480" cy="30" r="4"/>
      <circle cx="230" cy="75" r="4"/><circle cx="450" cy="75" r="4"/><circle cx="300" cy="120" r="9" opacity=".9"/></g>
    <g fill="#6D84A3" font-family="Inter" font-size="10"><text x="40" y="22">Dati</text><text x="40" y="67">Processi</text><text x="40" y="112">Produzione</text></g>
  </svg>
</div>
<p class="small narrow">{e(UI["illustration_style"])}</p>
""", "dark", 7, "Interfaccia"))

# 8 — Voce e tono
pers = "".join(f'<span class="tag">{e(p)}</span>' for p in V["personality"])
princ = "".join(
    f'<div class="card"><h4>{e(p["name"])}</h4><p class="small">{e(p["description"])}</p>'
    + "".join(f'<p class="quote">“{e(x)}”</p>' for x in p.get("examples", [])) + "</div>"
    for p in V["principles"])
pref = "".join(f'<span class="tag ok">{e(x)}</span>' for x in V["preferred_terms"])
avoid = "".join(f'<span class="tag no">{e(x)}</span>' for x in V["avoid"])
pages.append(page(f"""
<div class="eyebrow">06 — Voce e tono</div>
<h2 class="d-l">Come parliamo</h2>
<p class="narrow">{e(V["language"])} Il tono è quello di un partner senior: chiaro, concreto, mai entusiasta per principio.</p>
<div class="tags">{pers}</div>
<div class="two">{princ}</div>
<div class="two">
  <div><h5>Parole nostre</h5><div class="tags">{pref}</div></div>
  <div><h5>Da evitare</h5><div class="tags">{avoid}</div></div>
</div>
<p class="small muted">{e(data["meta"]["source"])} {e(data["meta"]["notes"])}</p>
""", "light", 8, "Voce e tono"))

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif&family=Inter:wght@400;500;700&display=block');
@page { size: A4; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: Inter, 'Helvetica Neue', Arial, sans-serif; font-size: 9.5pt; line-height: 1.55;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 210mm; height: 297mm; padding: 22mm 18mm 20mm; position: relative; overflow: hidden;
  page-break-after: always; display: flex; flex-direction: column; gap: 6mm; }
.dark { background: #101B2B; color: #DFE9F8; }
.light { background: #F2F5F9; color: #101B2B; }
.dark p { color: #94A9C6; }
.light p { color: #3A4D66; }
.phead { position: absolute; top: 9mm; left: 18mm; right: 18mm; display: flex; justify-content: space-between;
  font-size: 7pt; letter-spacing: .08em; text-transform: uppercase; color: #6D84A3; }
.pnum { position: absolute; bottom: 9mm; right: 18mm; font-family: 'Instrument Serif'; font-size: 14pt; color: #6D84A3; }
.grid-bg { position: absolute; inset: 0; background-image: linear-gradient(90deg, rgba(223,233,248,.045) 1px, transparent 1px),
  linear-gradient(rgba(223,233,248,.045) 1px, transparent 1px); background-size: 12mm 12mm; z-index: 0; }
.glow { position: absolute; width: 180mm; height: 180mm; right: -60mm; top: 40mm;
  background: radial-gradient(circle, rgba(58,77,102,.55), transparent 62%); }
.page > *:not(.phead):not(.pnum):not(.grid-bg):not(.glow) { position: relative; z-index: 1; }
.cover-page { background: linear-gradient(105deg, #010100 18%, rgba(1,1,0,.72) 52%, #101B2B 100%); }
.cover > svg { align-self: flex-start; }
.cover { height: 100%; display: flex; flex-direction: column; justify-content: space-between; }
.cover .lead { max-width: 120mm; margin-top: 6mm; }
.cover-foot { display: flex; justify-content: space-between; font-size: 8pt; color: #6D84A3; border-top: 1px solid #3A4D66; padding-top: 4mm; }
.eyebrow { font-size: 7.5pt; letter-spacing: .12em; text-transform: uppercase; color: #6D84A3; }
.d-xl, .d-l, .d-s, h4 { font-family: 'Instrument Serif', 'Times New Roman', serif; font-weight: 400; letter-spacing: -.015em; line-height: .98; }
.d-xl { font-size: 62pt; margin-top: 4mm; }
.d-l { font-size: 40pt; }
.d-s { font-size: 18pt; margin-bottom: 2mm; }
h4 { font-size: 15pt; margin-bottom: 1.5mm; }
h5 { font-size: 7.5pt; letter-spacing: .1em; text-transform: uppercase; font-weight: 500; margin-bottom: 2.5mm; }
.dark h5 { color: #DFE9F8; } .light h5 { color: #101B2B; }
.lead { font-size: 12.5pt; line-height: 1.5; }
.narrow { max-width: 150mm; }
.small { font-size: 8.5pt; }
.muted { color: #6D84A3 !important; margin-top: auto; font-size: 7.5pt; }
.two, .three, .four, .seven { display: grid; gap: 5mm; }
.two { grid-template-columns: 1fr 1fr; } .three { grid-template-columns: repeat(3, 1fr); }
.four { grid-template-columns: repeat(4, 1fr); } .seven { grid-template-columns: repeat(7, 1fr); gap: 3mm; }
.card { border-top: 1px solid #3A4D66; padding-top: 3.5mm; }
.light .card { border-color: #94A9C6; }
.step { border-left: 1px solid #3A4D66; padding-left: 3.5mm; }
.stepn { font-family: 'Instrument Serif'; font-size: 22pt; color: #6D84A3; line-height: 1; }
.cws { display: grid; grid-template-columns: repeat(3, 1fr); gap: 4mm; }
.cw { height: 42mm; display: flex; flex-direction: column; justify-content: center; align-items: center; gap: 5mm; }
.cw span { font-size: 7pt; letter-spacing: .06em; text-transform: uppercase; opacity: .75; }
.clear { border: 1px dashed #94A9C6; padding: 9mm; display: flex; justify-content: center; background: #fff; margin-bottom: 2mm; }
.clear-inner { outline: 1px solid #DFE9F8; }
.big-num { font-family: 'Instrument Serif'; font-size: 26pt; line-height: 1; color: #101B2B !important; margin-top: 2mm; }
.donts { list-style: none; display: grid; grid-template-columns: 1fr 1fr; gap: 1.5mm 6mm; font-size: 8.5pt; color: #3A4D66; }
.donts li::before { content: '✕'; color: #6D84A3; margin-right: 2.5mm; }
.donts.dots li::before { content: '—'; }
.sw { height: 30mm; padding: 3mm; display: flex; flex-direction: column; justify-content: space-between; }
.sw.big { height: 48mm; padding: 5mm; }
.swn { font-family: 'Instrument Serif'; font-size: 14pt; line-height: 1; }
.sw.big .swn { font-size: 26pt; }
.swv { font-size: 6.5pt; line-height: 1.4; opacity: .85; font-variant-numeric: tabular-nums; }
.sw.big .swv { font-size: 8pt; }
.swr { font-size: 7pt !important; margin-top: 2mm; line-height: 1.4; }
.ratio { display: flex; height: 12mm; font-size: 7.5pt; }
.ratio div { display: flex; align-items: center; padding: 0 3mm; white-space: nowrap; overflow: hidden; }
.grad { height: 34mm; display: flex; align-items: flex-end; padding: 3mm; }
.grad span { font-size: 7.5pt; color: #DFE9F8; letter-spacing: .05em; text-transform: uppercase; }
.tbl { width: 100%; border-collapse: collapse; font-size: 8.5pt; }
.tbl th { text-align: left; font-weight: 500; font-size: 7pt; text-transform: uppercase; letter-spacing: .08em; color: #6D84A3; padding: 1.5mm 2mm; }
.tbl td { border-top: 1px solid #E5EAF2; padding: 2mm; vertical-align: middle; color: #3A4D66; }
.light .tbl td { border-color: #D5DDE8; }
.pair { display: inline-block; width: 11mm; height: 8mm; line-height: 8mm; text-align: center; font-family: 'Instrument Serif'; font-size: 13pt; }
.scale td { padding: 1.1mm 2mm; color: #101B2B; }
.spec { font-size: 7pt; text-transform: uppercase; letter-spacing: .08em; color: #6D84A3 !important; width: 32mm; }
.spec span { text-transform: none; letter-spacing: 0; }
.fam { padding: 5mm; display: flex; flex-direction: column; gap: 2mm; }
.dark-card { background: #101B2B; color: #DFE9F8; }
.dark-card p { color: #94A9C6 !important; }
.btnrow { display: flex; gap: 5mm; }
.btn-p, .btn-s { border-radius: 9999px; padding: 3.2mm 8mm; font-weight: 500; font-size: 10.5pt; }
.btn-p { background: #DFE9F8; color: #101B2B; }
.btn-s { border: 1px solid #3A4D66; color: #DFE9F8; }
.diagram { background: #0A121E; padding: 5mm; border: 1px solid #3A4D66; }
.tags { display: flex; flex-wrap: wrap; gap: 2mm; }
.tag { border: 1px solid #94A9C6; border-radius: 9999px; padding: 1mm 3.5mm; font-size: 8pt; color: #101B2B; }
.tag.ok { background: #101B2B; color: #DFE9F8; border-color: #101B2B; }
.tag.no { color: #6D84A3; text-decoration: line-through; border-color: #D5DDE8; }
.quote { font-family: 'Instrument Serif'; font-size: 12.5pt !important; line-height: 1.25; color: #101B2B !important; margin-top: 1.5mm; }
"""

doc = f"""<!DOCTYPE html><html lang="it"><head><meta charset="utf-8">
<title>Tremendis — Brand guidelines</title><style>{CSS}</style></head>
<body>{''.join(pages)}</body></html>"""

out_html = HERE / "brand-guidelines.html"
out_pdf = HERE / "brand-guidelines.pdf"
out_html.write_text(doc)

if "--html-only" in sys.argv:
    sys.exit(0)
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                "--virtual-time-budget=15000", "--run-all-compositor-stages-before-draw",
                f"--print-to-pdf={out_pdf}", out_html.as_uri()], check=True,
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"Creato {out_pdf}")
