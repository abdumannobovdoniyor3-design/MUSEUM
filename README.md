# MUSEUM — Telegram tabrik muzeyi (MVP)

Bu loyiha Telegram bot + Telegram Mini App ko‘rinishidagi boshlang‘ich versiya.

## Nimalar bor?
- Bot `/start` buyrug‘ida Mini App tugmasini ko‘rsatadi.
- Muzey yaratish: sarlavha, kim uchun, mavzu va xabar.
- Rasm/video yuklash.
- Har bir muzey uchun ulashish havolasi.
- Havolani ochgan odam muzeyni ko‘radi.
- Muzeylar SQLite bazasida saqlanadi.

## 1. Talablar
- Python 3.11 yoki yangiroq
- Telegram akkaunt
- BotFather orqali ochilgan bot
- Mini App ishlashi uchun internetdagi HTTPS manzil (localhost Telegram ichida to‘liq ishlamaydi)

## 2. O‘rnatish (Windows)
Terminal/CMD oching va loyiha papkasiga kiring:

```bash
py -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

`.env.example` faylidan nusxa olib `.env` deb nomlang. `BOT_TOKEN` va `WEBAPP_URL` qiymatlarini kiriting.

## 3. Bot ochish
Telegramda @BotFather ga kiring:
1. `/newbot` yuboring.
2. Bot nomi va username tanlang.
3. Berilgan tokenni `.env` ichidagi `BOT_TOKEN` qatoriga qo‘ying.

## 4. Ishga tushirish
Birinchi terminal:
```bash
uvicorn app:app --host 0.0.0.0 --port 8000
```
Ikkinchi terminal:
```bash
py bot.py
```

`WEBAPP_URL` internetdagi HTTPS manzil bo‘lishi kerak va unda `/` bilan Mini App ochiladi. Serverni internetga chiqarish uchun HTTPS hosting kerak.

## Muhim
Bu MVP sinov uchun. Hozircha login Telegram WebApp initData tekshiruvi, fayl hajmi/MIME cheklovlari, moderatsiya, zaxira nusxa, admin panel va production xavfsizligi qo‘shilmagan. Ommaga chiqarishdan oldin bularni mustahkamlash kerak. Yuklangan media `uploads/` papkasida saqlanadi.
