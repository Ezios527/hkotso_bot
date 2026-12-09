import asyncio
import logging
import os
from pathlib import Path
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, BufferedInputFile
from aiogram.exceptions import TelegramForbiddenError
from dotenv import load_dotenv
from parser import get_schedule
import database as db

load_dotenv(Path(__file__).with_name('.env'))
dp = Dispatcher()
keyboard = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text='📅 Расписание')], [KeyboardButton(text='🔔 Подписаться'), KeyboardButton(text='🔕 Отписаться')], [KeyboardButton(text='ℹ️ Помощь')]], resize_keyboard=True)

async def send_schedule(bot, chat_id, item, prefix=''):
    title = item['title']
    filename = title[:150] + ('' if title.lower().endswith('.pdf') else '.pdf')
    await bot.send_document(chat_id, BufferedInputFile(item['content'], filename=filename), caption=(prefix+title)[:1024])

@dp.message(Command('start'))
async def start(message: Message):
    await message.answer('Бот расписания ХКОТСО. Выберите действие.', reply_markup=keyboard)

@dp.message(Command('schedule'))
@dp.message(F.text == '📅 Расписание')
async def schedule(message: Message, bot: Bot):
    await message.answer('Получаю расписание…')
    try:
        items = await get_schedule()
        if not items:
            await message.answer('PDF-файлы не найдены на сайте.')
        for item in items:
            await send_schedule(bot, message.chat.id, item)
    except Exception:
        logging.exception('Ошибка получения расписания')
        await message.answer('Не удалось получить расписание. Попробуйте позже.')

@dp.message(Command('subscribe'))
@dp.message(F.text == '🔔 Подписаться')
async def subscribe(message: Message):
    db.add_user(message.chat.id)
    await message.answer('Вы подписались на обновления.')

@dp.message(Command('unsubscribe'))
@dp.message(F.text == '🔕 Отписаться')
async def unsubscribe(message: Message):
    db.remove_user(message.chat.id)
    await message.answer('Вы отписались от обновлений.')

@dp.message(Command('help'))
@dp.message(F.text == 'ℹ️ Помощь')
async def help_command(message: Message):
    await message.answer('/schedule — расписание\n/subscribe — подписаться\n/unsubscribe — отписаться\nПроверка каждые 15 минут.')

async def check_updates(bot):
    while True:
        try:
            for item in await get_schedule():
                h = item['hash']
                if db.is_known(h):
                    continue
                all_sent = True
                for chat_id in db.get_users():
                    if db.delivered(chat_id, h):
                        continue
                    try:
                        await send_schedule(bot, chat_id, item, '🔔 Обновление расписания!\n')
                        db.mark_delivered(chat_id,h)
                    except TelegramForbiddenError:
                        db.remove_user(chat_id)
                    except Exception:
                        all_sent = False
                        logging.exception('Ошибка рассылки')
                if all_sent:
                    db.save_file(h)
        except Exception:
            logging.exception('Ошибка проверки сайта')
        await asyncio.sleep(900)

async def main():
    logging.basicConfig(level=logging.INFO)
    token = os.getenv('BOT_TOKEN')
    if not token:
        raise RuntimeError('Укажите BOT_TOKEN в файле .env')
    db.init_db()
    async with Bot(token=token) as bot:
        task = asyncio.create_task(check_updates(bot))
        try:
            await dp.start_polling(bot, close_bot_session=False)
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)

if __name__ == '__main__':
    asyncio.run(main())
