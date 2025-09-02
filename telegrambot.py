# telegram_bot.py — puente entre Telegram y tu bot Flask local
# Requisitos: python-telegram-bot==20.7, requests
import os
import json
import logging
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, CommandHandler, filters

# === CONFIG ===
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN") or "8173015112:AAEsC0IfRvArQAqxuZ8WA4HwHX0UlWkAc6o"
API_URL = os.getenv("BOT_API_URL") or "http://127.0.0.1:5000/message"  # tu Flask local
TIMEOUT_S = 15

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    level=logging.INFO,
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Soy el bot de Saltikas. Escribe MENÚ o PEDIR para empezar.")

async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Recibe texto de Telegram, lo envía a tu API y devuelve la respuesta."""
    if not update.message or not update.message.text:
        return

    user_id = str(update.effective_user.id)  # usaremos el chat/user id como 'user'
    text = update.message.text

    payload = {"user": user_id, "text": text}
    try:
        resp = requests.post(API_URL, json=payload, timeout=TIMEOUT_S)
        resp.raise_for_status()
        data = resp.json()
        reply = data.get("reply") or "⚠️ Sin respuesta del bot."
    except Exception as e:
        logging.exception("Error llamando a la API local")
        reply = "⚠️ No pude contactar al bot local. ¿Está corriendo en 127.0.0.1:5000?"

    await update.message.reply_text(reply)

def main():
    if TELEGRAM_TOKEN == "8173015112:AAEsC0IfRvArQAqxuZ8WA4HwHX0UlWkAc6o":
        raise SystemExit("Configura TELEGRAM_TOKEN en el archivo o variable de entorno.")

    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))

    logging.info("Telegram bot escuchando (polling). Ctrl+C para salir.")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
