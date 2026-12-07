
import os
import json
import uuid
import sqlite3
import asyncio
from pathlib import Path
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    WebAppInfo
)

load_dotenv()

ROOT = Path(__file__).parent
UPLOADS = ROOT / "uploads"
UPLOADS.mkdir(exist_ok=True)

DB = ROOT / "museum.db"

TOKEN = os.getenv("BOT_TOKEN", "")
WEBAPP_URL = os.getenv("WEBAPP_URL", "")


def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    with db() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS museums (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                recipient TEXT NOT NULL,
                theme TEXT NOT NULL,
                message TEXT NOT NULL,
                character TEXT NOT NULL,
                media TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)


init_db()


@asynccontextmanager
async def lifespan(app: FastAPI):
    bot = None
    polling_task = None

    if TOKEN and WEBAPP_URL.startswith("https://"):
        bot = Bot(TOKEN)
        dp = Dispatcher()

        @dp.message(CommandStart())
        async def start(message: Message):
            keyboard = ReplyKeyboardMarkup(
                keyboard=[
                    [
                        KeyboardButton(
                            text="🏛 Muzey yaratish",
                            web_app=WebAppInfo(url=WEBAPP_URL)
                        )
                    ]
                ],
                resize_keyboard=True
            )

            await message.answer(
                "🏛 MUSEUM — tabriklar muzeyiga xush kelibsiz!\n\n"
                "O‘zingizga xos tabrik muzeyi yarating, rasm yoki video "
                "qo‘shing va maxsus havolani yaqinlaringiz bilan ulashing.",
                reply_markup=keyboard
            )

        polling_task = asyncio.create_task(
            dp.start_polling(bot, handle_signals=False)
        )

    try:
        yield
    finally:
        if polling_task:
            polling_task.cancel()
            with suppress(asyncio.CancelledError):
                await polling_task

        if bot:
            await bot.session.close()


app = FastAPI(
    title="MUSEUM API",
    lifespan=lifespan
)


@app.get("/")
def home():
    return FileResponse(ROOT / "static" / "index.html")


@app.post("/api/museums")
async def create_museum(
    title: str = Form(...),
    recipient: str = Form(...),
    theme: str = Form(...),
    message: str = Form(...),
    character: str = Form(...),
    media: list[UploadFile] = File(default=[])
):
    museum_id = uuid.uuid4().hex[:10]
    saved = []

    for item in media[:8]:
        if not item.filename:
            continue

        suffix = Path(item.filename).suffix.lower()

        if suffix not in {
            ".jpg", ".jpeg", ".png", ".webp", ".mp4", ".webm"
        }:
            continue

        data = await item.read()

        if len(data) > 25 * 1024 * 1024:
            continue

        name = f"{museum_id}_{uuid.uuid4().hex[:8]}{suffix}"

        (UPLOADS / name).write_bytes(data)

        kind = "video" if suffix in {".mp4", ".webm"} else "image"

        saved.append({
            "url": f"/uploads/{name}",
            "kind": kind,
            "name": item.filename
        })

    with db() as con:
        con.execute(
            """
            INSERT INTO museums
            (id, title, recipient, theme, message, character, media)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                museum_id,
                title[:100],
                recipient[:40],
                theme[:30],
                message[:2000],
                character[:20],
                json.dumps(saved)
            )
        )

    return {
        "id": museum_id,
        "url": f"/m/{museum_id}"
    }


@app.get("/api/museums/{museum_id}")
def get_museum(museum_id: str):
    with db() as con:
        row = con.execute(
            "SELECT * FROM museums WHERE id=?",
            (museum_id,)
        ).fetchone()

    if not row:
        raise HTTPException(404, "Muzey topilmadi")

    result = dict(row)
    result["media"] = json.loads(result["media"])

    return result


@app.get("/m/{museum_id}")
def museum_page(museum_id: str):
    return FileResponse(ROOT / "static" / "index.html")


app.mount(
    "/uploads",
    StaticFiles(directory=UPLOADS),
    name="uploads"
)

app.mount(
    "/static",
    StaticFiles(directory=ROOT / "static"),
    name="static"
)
