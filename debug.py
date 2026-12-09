import asyncio
import aiohttp

from bs4 import BeautifulSoup
from pathlib import Path

async def main():
    url = "https://hkotso.ru/studentu/zameny-v-raspisanii"

    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            html = await response.text()

            print("Статус:", response.status)
            print("Адрес:", response.url)
            print("Кодировка:", response.charset)

    Path("page.html").write_text(html, encoding="utf-8")

    soup = BeautifulSoup(html, "html.parser")

    print("Заголовок:", soup.title)

    for link in soup.find_all("a", href=True):
        print(link.get_text(strip=True), link["href"])

asyncio.run(main())