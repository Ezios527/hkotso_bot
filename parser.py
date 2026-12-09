import hashlib
from playwright.async_api import async_playwright

URL = "https://hkotso.ru/studentu/zameny-v-raspisanii"

SELECTOR = '#block-views-content-file a[type^="application/pdf"]'

async def get_schedule():
    schedule = []

    async with async_playwright() as p:

        browser = await p.chromium.launch(
            headless=True
        )

        try:
            context = await browser.new_context()
            page = await context.new_page()

            print("Загрузка сайта ХКОТСО...")

            await page.goto(
                URL,
                wait_until="domcontentloaded",
                timeout=60000
            )

            await page.wait_for_selector(
                "#block-views-content-file",
                timeout=60000
            )

            links = await page.locator(
                SELECTOR
            ).evaluate_all("""
                elements => elements.map(element => ({
                    title: element.textContent.trim(),
                    url: element.href
                }))
            """)

            print("Найдено расписаний:", len(links))

            for link in links:
                title = link["title"]
                file_url = link["url"]

                print("Скачивание:", title)

                try:
                    response = await context.request.get(
                        file_url,
                        timeout=60000
                    )

                    if not response.ok:
                        print("Ошибка HTTP:", response.status)
                        continue

                    content = await response.body()

                    if not content.startswith(b"%PDF"):
                        print("Полученный файл не является PDF")
                        continue

                    schedule.append({
                        "title": title,
                        "url": file_url,
                        "content": content,
                        "hash": hashlib.sha256(
                            content
                        ).hexdigest()
                    })

                    print("PDF успешно скачан!")

                except Exception as error:
                    print("Ошибка скачивания:", error)

        finally:
            await browser.close()

    return schedule