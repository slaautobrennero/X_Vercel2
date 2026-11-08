"""Cattura le schermate del portale (dati demo) per la presentazione. Uso: python cattura.py"""
import asyncio
from pathlib import Path

from dotenv import dotenv_values
from playwright.async_api import async_playwright

URL = dotenv_values("/app/frontend/.env")["REACT_APP_BACKEND_URL"].rstrip("/")
OUT = Path("/app/frontend/public/presentazione/img")
PWD = "DemoSla2026!"
DESK = {"viewport": {"width": 1440, "height": 860}, "device_scale_factor": 1.5}
MOB = {"viewport": {"width": 390, "height": 844}, "device_scale_factor": 2, "is_mobile": True, "has_touch": True}

SCATTI = [
    # (file, utente, pagina, dispositivo, azione)
    ("login", None, "/login", MOB, None),
    ("dashboard", "mario.rossi", "/", DESK, None),
    ("rimborsi", "mario.rossi", "/rimborsi", DESK, None),
    ("nuovo_rimborso", "mario.rossi", "/rimborsi", DESK, "nuovo"),
    ("approvazione", "paolo.verdi", "/rimborsi", DESK, None),
    ("documenti", "anna.gallo", "/documenti", DESK, None),
    ("bacheca_mobile", "anna.gallo", "/bacheca", MOB, None),
    ("registrazioni", "laura.bianchi", "/utenti", DESK, None),
    ("report", "giulia.neri", "/report", DESK, None),
    ("impostazioni", "superadmin@sla.it", "/impostazioni", DESK, None),
    ("profilo_mobile", "mario.rossi", "/profilo", MOB, "scroll_push"),
    ("guida", "anna.gallo", "/guida", DESK, None),
    ("bacheca_nazionale", "franco.esposito", "/bacheca", DESK, "nuovo_comunicato"),
]


async def login(page, utente):
    email = utente if "@" in utente else f"{utente}@demo-sla.it"
    pwd = "SlaAdmin2024!" if utente.startswith("superadmin") else PWD
    await page.goto(f"{URL}/login")
    await page.fill('[data-testid="login-email-input"]', email)
    await page.fill('[data-testid="login-password-input"]', pwd)
    await page.click('[data-testid="login-submit-btn"]')
    await page.wait_for_timeout(3500)


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for nome, utente, path, dev, azione in SCATTI:
            ctx = await browser.new_context(**dev, locale="it-IT")
            await ctx.add_init_script("try{localStorage.setItem('cookie_consent', JSON.stringify({necessari:true,data:new Date().toISOString()}))}catch(e){}")
            page = await ctx.new_page()
            if utente:
                await login(page, utente)
            await page.goto(f"{URL}{path}")
            await page.wait_for_timeout(3000)
            for testo in ("Accetta", "Ho capito", "Accetto"):
                b = page.get_by_role("button", name=testo)
                if await b.count():
                    await b.first.click(force=True)
                    await page.wait_for_timeout(500)
            banner = page.locator('[data-testid="nuovi-docs-banner"] button')
            if await banner.count():
                await banner.last.click(force=True)
                await page.wait_for_timeout(600)
            if azione == "nuovo":
                await page.click('[data-testid="new-rimborso-btn"]')
                await page.wait_for_timeout(1500)
            elif azione == "nuovo_comunicato":
                await page.locator('button:has-text("Nuovo")').first.click()
                await page.wait_for_timeout(1200)
                await page.fill('input[data-testid="annuncio-titolo-input"]', "Congresso Nazionale SLA - 23 giugno")
                await page.fill('textarea', "Il Congresso Nazionale si terrà il 23 giugno. Tutte le RSA sono invitate a partecipare.")
                await page.locator('[data-testid="annuncio-destinatari-select"]').select_option("rsa")
                await page.locator('[data-testid="annuncio-destinatari-select"]').scroll_into_view_if_needed()
            elif azione == "scroll_push":
                el = page.locator('[data-testid="notifiche-push-card"]')
                if await el.count():
                    await el.scroll_into_view_if_needed()
            await page.wait_for_timeout(800)
            await page.screenshot(path=str(OUT / f"{nome}.jpg"), type="jpeg", quality=82)
            print("ok", nome)
            await ctx.close()
        await browser.close()


asyncio.run(main())
