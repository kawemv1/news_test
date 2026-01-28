import asyncio
import logging
import os
import sys
from datetime import datetime
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from apscheduler.schedulers.asyncio import AsyncIOScheduler

# Import local modules
import database
import scraper
import ai_service

# --- CONFIG ---
load_dotenv()
API_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID")

# Логирование в stdout (чтобы было видно в терминале)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    stream=sys.stdout
)

# Проверка токена
if not API_TOKEN:
    print("❌ ОШИБКА: Токен бота не найден! Проверьте файл .env")
    sys.exit(1)

# Initialize Bot
bot = Bot(token=API_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
scheduler = AsyncIOScheduler()

# --- KEYBOARDS ---
def get_main_keyboard():
    builder = ReplyKeyboardBuilder()
    builder.button(text="📥 Загрузить еще 5 новостей")
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)

# --- FORMATTING ---
def format_caption(item):
    """Formatted text for the message."""
    pub_date = item.get('date')
    if not pub_date:
        pub_date = datetime.now().strftime("%d.%m.%Y")
    else:
        pub_date = str(pub_date)[:30]

    return (
        f"<b>📌 {item['title']}</b>\n\n"
        f"<b>🕒 Дата:</b> {pub_date}\n"
        f"<b>📝 Описание:</b> <i>{item['summary']}</i>\n\n"
        f"🔗 <a href='{item['url']}'>Читать первоисточник</a>"
    )

# --- LOGIC ---
async def process_news_flow(limit=5):
    """Scrape -> Filter -> AI -> Result"""
    try:
        raw_news = await scraper.get_fresh_news()
    except Exception as e:
        logging.error(f"Ошибка в scraper.get_fresh_news: {e}")
        return []

    unique_news = []
    
    # Фильтруем дубликаты
    for item in raw_news:
        is_dup, news_hash = database.is_duplicate(item['url'])
        if not is_dup:
            item['hash'] = news_hash
            unique_news.append(item)

    top_news = unique_news[:limit]
    processed_news = []
    
    # Генерируем описание
    for item in top_news:
        summary = await ai_service.generate_summary(item['title'], item.get('raw_text', ''))
        item['summary'] = summary
        
        database.save_news(item['hash'], item['title'], item['url'])
        processed_news.append(item)
        
    return processed_news

async def send_news_item(chat_id, item):
    """Sends photo with caption, or just text if photo fails."""
    caption = format_caption(item)
    
    try:
        if item.get('image') and item['image'].startswith('http'):
            await bot.send_photo(
                chat_id=chat_id,
                photo=item['image'],
                caption=caption
            )
        else:
            await bot.send_message(
                chat_id=chat_id,
                text=caption,
                disable_web_page_preview=False
            )
    except Exception as e:
        logging.error(f"Failed to send item {item['url']}: {e}")
        await bot.send_message(chat_id=chat_id, text=caption)

async def send_digest_routine():
    """Daily scheduled task"""
    logging.info("Запуск автоматической рассылки дайджеста...")
    news_batch = await process_news_flow(limit=5)
    
    if not news_batch: 
        logging.info("Нет новых новостей для авто-рассылки.")
        return

    header = f"<b>🌅 Ежедневный дайджест ({datetime.now().strftime('%d.%m.%Y')})</b>"
    try:
        await bot.send_message(ADMIN_ID, header)
        for item in news_batch:
            await send_news_item(ADMIN_ID, item)
            await asyncio.sleep(1) 
        
        await bot.send_message(
            ADMIN_ID, 
            "Хотите больше новостей?", 
            reply_markup=get_main_keyboard()
        )
    except Exception as e:
        logging.error(f"Ошибка при отправке рассылки: {e}")

# --- HANDLERS ---
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "👋 Бот-агрегатор запущен.\nНажмите кнопку ниже или используйте /now",
        reply_markup=get_main_keyboard()
    )

@dp.message(Command("now"))
async def cmd_now(message: types.Message):
    await message.answer("⏳ Собираю новости и генерирую описания...")
    news_batch = await process_news_flow(limit=5)
    
    if not news_batch:
        await message.answer(
            "На данный момент свежих новостей больше нет.\nПопробуйте позже.",
            reply_markup=get_main_keyboard()
        )
        return

    for item in news_batch:
        await send_news_item(message.chat.id, item)
        await asyncio.sleep(1)
    
    await message.answer("Готово!", reply_markup=get_main_keyboard())

@dp.message(F.text == "📥 Загрузить еще 5 новостей")
async def load_more_news(message: types.Message):
    await message.answer("🔎 Ищу еще новости в базе...")
    news_batch = await process_news_flow(limit=5)
    
    if not news_batch:
        await message.answer(
            "Пока это все свежие новости на сегодня. Загляните чуть позже! 😉", 
            reply_markup=get_main_keyboard()
        )
        return

    for item in news_batch:
        await send_news_item(message.chat.id, item)
        await asyncio.sleep(1)

    await message.answer("Вот еще порция новостей.", reply_markup=get_main_keyboard())

# --- MAIN ---
async def main():
    print("🚀 Запуск бота...")
    database.init_db()
    
    # Настройка расписания: 07:00 утра
    # Бот использует системное время сервера/компьютера.
    # Если у вас на Макбуке время Астаны (UTC+5), то сработает ровно в 7 утра.
    scheduler.add_job(send_digest_routine, 'cron', hour=7, minute=0)
    scheduler.start()
    
    print(f"✅ Бот запущен! Ожидаю сообщений...")
    print(f"⏰ Рассылка запланирована на 07:00 ежедневно.")
    
    # Запуск поллинга (бесконечный цикл)
    await dp.start_polling(bot)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("🛑 Бот остановлен пользователем")