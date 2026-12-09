import asyncio
from parser import get_schedule

async def main():
    print("Получение расписания...")

    try:
        items = await get_schedule()

        if not items:
            print("Расписание не найдено.")
            return

        print(f"Найдено файлов: {len(items)}")

        for i, item in enumerate(items, 1):
            print(item["title"])
            print(item["url"])

            filename = f"schedule_{i}.pdf"

            with open(filename, "wb") as file:
                file.write(item["content"])

            print(f"Сохранено: {filename}")

    except Exception as error:
        print(f"Ошибка: {error}")

if __name__ == "__main__":
    asyncio.run(main())