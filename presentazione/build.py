"""Genera presentazione (index.html), testo per il relatore (relatore.html) e QR. Uso: python build.py"""
import json
import re
from pathlib import Path

import qrcode

from contenuti import DOMINIO, SLIDE

OUT = Path("/app/frontend/public/presentazione")
ICONE = {
    "user-check": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><polyline points="16 11 18 13 22 9"/>',
    "timer": '<line x1="10" x2="14" y1="2" y2="2"/><line x1="12" x2="15" y1="14" y2="11"/><circle cx="12" cy="14" r="8"/>',
    "lock": '<rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>',
}


def frasi(testo):
    testo = testo.replace(DOMINIO.replace(".", " punto "), DOMINIO)
    return [f.strip() for f in re.split(r"(?<=[.!?])\s+(?=[A-ZÈÉ])", testo) if f.strip()]


def qr():
    img = qrcode.make(f"https://{DOMINIO}", box_size=12, border=2)
    img.save(OUT / "img" / "qr.png")


def dati():
    out = []
    for i, s in enumerate(SLIDE, 1):
        out.append({**s, "n": i, "audio": f"audio/{i:02d}_{s['id']}.mp3", "frasi": frasi(s["voce"]),
                    "icone_svg": [ICONE[k] for k in s.get("icone", [])]})
    return out


def relatore(slides):
    righe = []
    for s in slides:
        punti = "".join(f"<li>{p}</li>" for p in s["punti"])
        righe.append(f"""<section><h2><span>{s['n']:02d}</span>{s['titolo']}</h2>
<p class="dire">{s['voce']}</p>{f'<ul>{punti}</ul>' if punti else ''}
<p class="nota"><b>Consiglio:</b> {s['nota']}</p></section>""")
    return f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><title>Testo per il relatore - Portale SLA</title>
<style>body{{font-family:Georgia,serif;max-width:760px;margin:40px auto;padding:0 24px;color:#1f2937;line-height:1.6}}
h1{{font-family:Arial,sans-serif;color:#143766;margin-bottom:4px}}.sub{{color:#6b7280;font-family:Arial,sans-serif;margin-top:0}}
section{{border-top:2px solid #1E4D8C;padding:14px 0 8px;page-break-inside:avoid}}h2{{font-family:Arial,sans-serif;font-size:19px;color:#143766;margin:0 0 8px}}
h2 span{{display:inline-block;background:#1E4D8C;color:#fff;border-radius:4px;padding:0 8px;margin-right:10px;font-size:15px}}
.dire{{font-size:18px;margin:0 0 8px}}ul{{font-family:Arial,sans-serif;font-size:14px;color:#374151;margin:0 0 8px}}
.nota{{font-family:Arial,sans-serif;font-size:14px;background:#FFF7E6;border-left:4px solid #F2B43C;padding:8px 12px;margin:0}}
.info{{font-family:Arial,sans-serif;font-size:14px;background:#F2F5FA;padding:12px 16px;border-radius:6px}}@media print{{.noprint{{display:none}}}}</style></head><body>
<h1>Testo per il relatore</h1><p class="sub">Portale SLA - Congresso Nazionale - durata 8-10 minuti</p>
<div class="info"><b>Come usarlo.</b> Il testo in grande è quello da dire (circa 40 secondi per slide): leggilo con calma o usalo come traccia.
Sotto trovi i punti mostrati sullo schermo e un consiglio. Per andare avanti usa il telecomando, la freccia destra o la barra spaziatrice; <b>F</b> mette a schermo intero.
<span class="noprint"><br><button onclick="print()">Stampa o salva in PDF</button></span></div>
{''.join(righe)}</body></html>"""


def main():
    (OUT / "img").mkdir(parents=True, exist_ok=True)
    qr()
    slides = dati()
    tpl = Path(__file__).with_name("presentazione.template.html").read_text()
    (OUT / "index.html").write_text(tpl.replace("__SLIDES__", json.dumps(slides, ensure_ascii=False)).replace("__DOMINIO__", DOMINIO))
    (OUT / "relatore.html").write_text(relatore(slides))
    print("generati index.html, relatore.html, img/qr.png")


if __name__ == "__main__":
    main()
