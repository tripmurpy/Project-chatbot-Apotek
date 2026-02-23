"""
Apotek AI Bot — Entry Point
Usage: python main.py
"""

import logging
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters,
)

import os
from dotenv import load_dotenv
load_dotenv()

# We need the token directly since it was removed from config
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# index_csv is removed as rag_service automatically loads data now.
from src.bot.handlers import start_command, handle_text


# ── Logging ──────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    level=logging.WARNING,
)


def main():
    """Initialize services, register handlers, and start polling."""
    print("🚀 Memulai Apotek AI Bot...")

    if not TELEGRAM_BOT_TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN tidak ditemukan di .env. Silakan tambahkan.")
        return

    # Build Telegram application
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()

    # Register handlers (order matters: specific first)
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    print("✅ Bot siap! Menunggu pesan...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
