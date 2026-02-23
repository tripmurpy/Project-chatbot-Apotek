"""
Telegram Bot Handlers — /start and text messages.

Each handler follows the pattern:
  1. Receive update from Telegram
  2. Delegate to appropriate service
  3. Send formatted response back
"""

import logging
from telegram import Update
from telegram.ext import ContextTypes

from src.core.prompts import WELCOME_MESSAGE
from src.services.rag_service import generate_response

logger = logging.getLogger(__name__)


# ── Command Handlers ─────────────────────────────────────

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start — send welcome message."""
    await update.message.reply_text(WELCOME_MESSAGE, parse_mode="Markdown")


# ── Message Handlers ─────────────────────────────────────

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages — run RAG pipeline and reply."""
    user_text = update.message.text.strip()
    if not user_text:
        return

    await update.message.chat.send_action("typing")
    response = generate_response(user_text)
    await update.message.reply_text(response, parse_mode="Markdown")
