"""Crea il video MP4 (slide + voce + sottotitoli impressi). Uso: python video.py [anteprima]"""
import asyncio
import re
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
from dotenv import dotenv_values
from playwright.async_api import async_playwright

from build import frasi
from contenuti import SLIDE

URL = dotenv_values("/app/frontend/.env")["REACT_APP_BACKEND_URL"].rstrip("/") + "/presentazione/index.html"
PUB = Path("/app/frontend/public/presentazione")
TMP = Path("/tmp/video_sla")
FF = imageio_ffmpeg.get_ffmpeg_exe()
PAUSA = 0.9


def durata(mp3):
    err = subprocess.run([FF, "-i", str(mp3)], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


async def fotogrammi(solo=None):
    TMP.mkdir(exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        page = await b.new_page(viewport={"width": 1920, "height": 1080})
        for n, s in enumerate(SLIDE):
            if solo is not None and n not in solo:
                continue
            for k in range(len(frasi(s["voce"]))):
                await page.goto(f"{URL}?render={n}&frase={k}")
                await page.wait_for_timeout(1200 if k == 0 else 300)
                await page.screenshot(path=str(TMP / f"s{n:02d}_{k:02d}.png"))
            print("fotogrammi slide", n + 1)
        await b.close()


def monta():
    lista, audio = [], []
    for n, s in enumerate(SLIDE):
        mp3 = PUB / "audio" / f"{n + 1:02d}_{s['id']}.mp3"
        d = durata(mp3)
        fr = frasi(s["voce"])
        pesi = [len(f) for f in fr]
        for k, peso in enumerate(pesi):
            lista.append((TMP / f"s{n:02d}_{k:02d}.png", d * peso / sum(pesi) + (PAUSA if k == len(pesi) - 1 else 0)))
        audio.append((mp3, d))
    (TMP / "video.txt").write_text("".join(f"file '{f}'\nduration {t:.3f}\n" for f, t in lista) + f"file '{lista[-1][0]}'\n")
    filtro = "".join(f"[{k}:a]apad=pad_dur={PAUSA}[a{k}];" for k in range(len(audio)))
    filtro += "".join(f"[a{k}]" for k in range(len(audio))) + f"concat=n={len(audio)}:v=0:a=1[out]"
    ingressi = sum([["-i", str(m)] for m, _ in audio], [])
    subprocess.run([FF, "-y", *ingressi, "-filter_complex", filtro, "-map", "[out]", "-b:a", "128k", str(TMP / "voce.m4a")], check=True, capture_output=True)
    subprocess.run([FF, "-y", "-f", "concat", "-safe", "0", "-i", str(TMP / "video.txt"), "-i", str(TMP / "voce.m4a"),
                    "-vf", "fps=10,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "26", "-tune", "stillimage",
                    "-c:a", "copy", "-shortest", "-movflags", "+faststart", str(PUB / "presentazione-portale-sla.mp4")], check=True, capture_output=True)
    print("video creato:", PUB / "presentazione-portale-sla.mp4")


if __name__ == "__main__":
    if sys.argv[1:] == ["anteprima"]:
        asyncio.run(fotogrammi(solo={0, 4, 7, 11, 13}))
    else:
        asyncio.run(fotogrammi())
        monta()
