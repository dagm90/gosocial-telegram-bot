# -*- coding: utf-8 -*-
"""
GoSocial Digital Marketing Agency — Telegram client-support bot.

What it does
------------
- Greets clients and shows a menu of common questions (services, prices,
  portfolio, contact, hours).
- Answers free-typed questions by matching keywords (see faq_data.py).
- When it can't confidently answer, it forwards the client's question to
  you (the admin) in a private Telegram chat, and tells the client their
  message was passed on to the team.
- Logs every conversation to bot.log so you have a record of what clients
  asked.

Setup
-----
1. Create a bot with @BotFather on Telegram and copy the token it gives you.
2. Copy .env.example to .env and fill in:
     TELEGRAM_BOT_TOKEN = the token from BotFather
     ADMIN_CHAT_ID      = your own numeric Telegram chat id (see README.md
                           for how to get it)
3. pip install -r requirements.txt
4. python bot.py

Edit faq_data.py to change any of the answers — you do not need to touch
this file for normal content updates.
"""

import logging
import os
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer

from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

import ai_assistant
import faq_data

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID")  # optional but recommended

# Short per-chat memory so the AI can follow up on the same conversation.
# In-memory only: resets if the service restarts, which is fine for an FAQ
# bot (no long-term personal data is kept).
_CHAT_HISTORY: dict[int, list[dict]] = {}

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO,
    handlers=[
        logging.FileHandler("bot.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


def build_menu_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(label, callback_data=key)]
        for key, label in faq_data.MENU.items()
    ]
    return InlineKeyboardMarkup(buttons)


def match_keyword(text: str) -> str | None:
    """Return the best-matching FAQ key for free-typed text, or None."""
    text_lower = text.lower()
    best_key, best_score = None, 0
    for key, keywords in faq_data.KEYWORD_MAP.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        if score > best_score:
            best_key, best_score = key, score
    return best_key


async def notify_admin(context: ContextTypes.DEFAULT_TYPE, update: Update, question: str) -> None:
    if not ADMIN_CHAT_ID:
        logger.warning("ADMIN_CHAT_ID is not set — unanswered question was not forwarded.")
        return
    user = update.effective_user
    chat_id = update.effective_chat.id
    text = (
        f"📩 *New client question* ({datetime.now().strftime('%Y-%m-%d %H:%M')})\n"
        f"From: {user.full_name} (@{user.username or 'no_username'})\n"
        f"Chat ID: `{chat_id}`\n\n"
        f"\"{question}\"\n\n"
        f"Reply to the client directly in Telegram using chat ID {chat_id}, "
        "or add a keyword to faq_data.py so the bot can answer this itself next time."
    )
    try:
        await context.bot.send_message(
            chat_id=ADMIN_CHAT_ID, text=text, parse_mode=ParseMode.MARKDOWN
        )
    except Exception:
        logger.exception("Failed to notify admin.")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        faq_data.WELCOME_MESSAGE,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=build_menu_keyboard(),
    )


async def menu_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("How can I help?", reply_markup=build_menu_keyboard())


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    key = query.data
    answer = faq_data.ANSWERS.get(key)
    if answer:
        await query.message.reply_text(answer, parse_mode=ParseMode.MARKDOWN)
        logger.info("Answered via menu button: %s", key)
        if key == "human":
            await notify_admin(context, update, "(tapped 'Talk to a Human')")
    await query.message.reply_text("Anything else?", reply_markup=build_menu_keyboard())


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.message.text or ""
    chat_id = update.effective_chat.id
    logger.info("Client asked: %s", text)

    history = _CHAT_HISTORY.get(chat_id, [])
    try:
        result = await ai_assistant.ask_ai(text, history)
    except Exception:
        logger.exception("AI request failed; falling back to keyword match.")
        key = match_keyword(text)
        if key:
            result = {"reply": faq_data.ANSWERS[key], "escalate": key == "human", "raw": None}
        else:
            result = {"reply": faq_data.DEFAULT_FALLBACK, "escalate": True, "raw": None}

    await update.message.reply_text(result["reply"])

    # Keep the exchange in this chat's short-term memory so follow-up
    # questions have context. Store the raw model output (when we have one)
    # so the assistant's own reply format stays consistent turn to turn.
    assistant_turn = result.get("raw") or result["reply"]
    history = history + [
        {"role": "user", "content": text},
        {"role": "assistant", "content": assistant_turn},
    ]
    _CHAT_HISTORY[chat_id] = history[-ai_assistant.MAX_HISTORY_MESSAGES:]

    if result["escalate"]:
        await notify_admin(context, update, text)

    await update.message.reply_text("Anything else?", reply_markup=build_menu_keyboard())


class _HealthCheckHandler(BaseHTTPRequestHandler):
    """Minimal HTTP handler so this can run as a Render free-tier Web
    Service (which requires something listening on $PORT), while the
    actual bot logic below still runs as normal Telegram long-polling."""

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"GoSocial Telegram bot is running.")

    def log_message(self, format, *args):
        pass  # keep bot.log focused on client conversations, not HTTP pings


def _start_health_check_server() -> None:
    port = int(os.getenv("PORT", "10000"))
    server = HTTPServer(("0.0.0.0", port), _HealthCheckHandler)
    logger.info("Health-check server listening on port %s", port)
    server.serve_forever()


def main() -> None:
    if not TOKEN:
        raise SystemExit(
            "TELEGRAM_BOT_TOKEN is not set. Copy .env.example to .env and fill it in."
        )

    threading.Thread(target=_start_health_check_server, daemon=True).start()

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu_command))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))

    logger.info("Bot starting (polling mode)...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
