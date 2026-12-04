import asyncio, os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, WebAppInfo

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN", "")
WEBAPP_URL = os.getenv("WEBAPP_URL", "")

async def main():
    if not TOKEN or "PASTE_" in TOKEN:
        raise RuntimeError(".env faylida BOT_TOKEN kiriting")
    if not WEBAPP_URL.startswith("https://"):
        raise RuntimeError(".env faylida WEBAPP_URL uchun HTTPS manzil kiriting")
    bot = Bot(TOKEN)
    dp = Dispatcher()

    @dp.message(CommandStart())
    async def start(message: Message):
        keyboard = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="🏛 Muzey yaratish", web_app=WebAppInfo(url=WEBAPP_URL))]],
            resize_keyboard=True
        )
        await message.answer(
            "🏛 MUSEUM — tabriklar muzeyiga xush kelibsiz!\n\n"
            "O‘zingizga xos tabrik muzeyi yarating, rasm yoki video qo‘shing "
            "va maxsus havolani yaqinlaringiz bilan ulashing.",
            reply_markup=keyboard
        )

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
