import asyncio
import logging
import os
from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, PreCheckoutQuery, LabeledPrice, SuccessfulPayment

# --- ВПИСАНО ---
BOT_TOKEN = "8934343911:AAHXb-l1Baqmrupv4H_SpKjZqBWTIooUDiE"
OWNER_ID = 5391017488
# -----------------------------

logging.basicConfig(level=logging.INFO)
bot = Bot(BOT_TOKEN)
dp = Dispatcher()

@dp.message(F.text == "/start")
async def start(m: Message):
    await m.answer_invoice(
        title="Подписка PRO",
        description="Доступ к премиум-функциям на 30 дней",
        payload="pro_30d",
        currency="XTR",
        prices=[LabeledPrice(label="PRO", amount=100)],
        provider_token="",
    )

@dp.pre_checkout_query()
async def pre_checkout(q: PreCheckoutQuery):
    await q.answer(ok=True)

@dp.message(F.successful_payment)
async def on_paid(m: Message):
    p: SuccessfulPayment = m.successful_payment
    await bot.send_message(
        OWNER_ID,
        f"💰 +{p.total_amount} ⭐ от @{m.from_user.username or m.from_user.id}\n"
        f"charge_id={p.telegram_payment_charge_id}"
    )
    await m.answer("Спасибо! Активация в течение 24ч.")

# --- ЗАГЛУШКА ДЛЯ RENDER (чтобы он не убивал бота) ---
async def handle(request):
    return web.Response(text="Bot is running")

async def start_web_server():
    app = web.Application()
    app.router.add_get('/', handle)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', int(os.environ.get("PORT", 8080)))
    await site.start()
    print("Веб-сервер запущен на порту", os.environ.get("PORT", 8080))

async def main():
    # Запускаем веб-сервер и бота одновременно
    await start_web_server()
    print("Бот запущен и слушает Telegram...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
