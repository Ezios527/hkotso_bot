import asyncio
from playwright.async_api import async_playwright
from pathlib import Path

URL = "https://hkotso.ru/studentu/zameny-v-raspisanii"

async def main():
    async with async_playwright() as p:

        browser = await p.chromium.launch(
            headless=False
        )

        page = await browser.new_page()

        await page.goto(
            URL,
            wait_until="domcontentloaded"
        )

        input("После загрузки страницы нажми Enter: ")

        html = await page.content()

        Path("browser_page.html").write_text(
            html,
            encoding="utf-8"
        )

        print("Заголовок:", await page.title())

        await browser.close()

asyncio.run(main())