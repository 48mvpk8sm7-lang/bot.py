import asyncio
import logging
import os
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, PreCheckoutQuery, LabeledPrice, SuccessfulPayment
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

# --- ВПИСАНО ---
BOT_TOKEN = "8934343911:AAEeZjlx0vi21dzr3gTWllLnfTE_nGYkDQ"
OWNER_ID = 5391017488
WEBHOOK_HOST = "https://bot-py-skvh.onrender.com"  # Без слэша на конце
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

async def on_startup(app: web.Application):
    webhook_url = f"{WEBHOOK_HOST}/webhook"
    await bot.set_webhook(webhook_url)
    print(f"Webhook установлен: {webhook_url}")

def main():
    app = web.Application()
    
    # Привязываем функцию запуска к приложению
    app.on_startup.append(on_startup)
    
    webhook_requests_handler = SimpleRequestHandler(dispatcher=dp, bot=bot)
    webhook_requests_handler.register(app, path="/webhook")
    setup_application(app, dp, bot=bot)
    
    # Render автоматически подставит нужный порт, 
    # но мы дадим дефолтный 8080 на случай сбоя
    port = int(os.environ.get("PORT", 8080))
    web.run_app(app, host="0.0.0.0", port=port)

if __name__ == "__main__":
    main()
