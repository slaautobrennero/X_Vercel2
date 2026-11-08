"""Genera la voce narrante (un mp3 per slide). Uso: python tts.py"""
import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv
from emergentintegrations.llm.openai import OpenAITextToSpeech

from contenuti import SLIDE

load_dotenv("/app/backend/.env")
OUT = Path("/app/frontend/public/presentazione/audio")


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tts = OpenAITextToSpeech(api_key=os.getenv("EMERGENT_LLM_KEY"))
    for i, s in enumerate(SLIDE, 1):
        dest = OUT / f"{i:02d}_{s['id']}.mp3"
        audio = await tts.generate_speech(text=s["voce"], model="tts-1-hd", voice="onyx", speed=1.0)
        dest.write_bytes(audio)
        print("ok", dest.name, len(audio))


asyncio.run(main())
