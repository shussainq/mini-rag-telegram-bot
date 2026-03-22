"""
Mini-RAG Telegram Bot — app.py
================================
Commands:
  /start   - Welcome message
  /help    - Show usage instructions
  /ask     - Ask a question from the knowledge base
  /history - Show the last 3 questions asked by this user
"""

import sys
sys.path.insert(0, r"C:\pkgs")  # packages installed here due to Windows path-length limit

# Force UTF-8 output so emoji in print() don't crash on Windows console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import logging
from collections import defaultdict

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from rag_engine import RAGEngine

# ============================================================
#  🔑  CONFIGURATION — Paste your BotFather token below
# ============================================================
BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN_HERE"

# ── Logging setup ────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ── Initialise RAG engine (runs at startup) ──────────────────
rag = RAGEngine()
rag.load_and_index()

# ── Per-user message history  (last 3 queries) ──────────────
user_history: dict = defaultdict(list)


# ─────────────────────────────────────────────────────────────
# /start
# ─────────────────────────────────────────────────────────────
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "👋 *Welcome to Mini RAG Bot!*\n\n"
        "I answer questions from a curated knowledge base using AI.\n\n"
        "*Available commands:*\n"
        "• `/ask <your question>` — Get an AI-powered answer\n"
        "• `/history` — See your last 3 questions\n"
        "• `/help` — Show detailed help\n\n"
        "_Try:_ `/ask What is the leave policy?`"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


# ─────────────────────────────────────────────────────────────
# /help
# ─────────────────────────────────────────────────────────────
async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "📖 *Mini RAG Bot — Help*\n\n"
        "*Commands:*\n"
        "• `/ask <question>` — Ask anything from the knowledge base\n"
        "  _Example:_ `/ask What is overfitting?`\n\n"
        "• `/history` — View your last 3 queries\n"
        "• `/start` — Show the welcome message\n"
        "• `/help` — Show this help message\n\n"
        "*Knowledge Base Topics:*\n"
        "📘 Company Policy\n"
        "💻 Tech FAQ (Python, ML, APIs, Docker, RAG)\n"
        "🍳 Recipes\n"
        "🐍 Python Tips & Tricks\n"
        "📊 Data Science Concepts\n\n"
        "_Answers cite their source document automatically._"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


# ─────────────────────────────────────────────────────────────
# /ask  ← main RAG command
# ─────────────────────────────────────────────────────────────
async def cmd_ask(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    query   = " ".join(context.args).strip()

    if not query:
        await update.message.reply_text(
            "❗ Please include a question.\n_Example:_ `/ask How many leave days do I get?`",
            parse_mode="Markdown",
        )
        return

    # Acknowledge quickly so user knows bot is working
    thinking_msg = await update.message.reply_text("🔍 Searching knowledge base…")

    try:
        answer_text, sources, from_cache = rag.answer(query)

        # Format reply
        sources_fmt = ", ".join(f"`{s}`" for s in sources)
        cache_note  = " _(cached)_" if from_cache else ""

        reply = (
            f"*❓ Question:*\n{query}\n\n"
            f"*🤖 Answer:*\n{answer_text}\n\n"
            f"*📄 Sources:* {sources_fmt}{cache_note}"
        )

        # Store query in per-user history (keep last 3)
        user_history[user_id].append(query)
        if len(user_history[user_id]) > 3:
            user_history[user_id].pop(0)

        # Edit the "Searching…" message with the actual answer
        await thinking_msg.edit_text(reply, parse_mode="Markdown")

    except Exception as exc:
        logger.exception("Error in /ask handler: %s", exc)
        await thinking_msg.edit_text(
            "❌ Something went wrong. Please make sure *Ollama* is running:\n"
            "```\nollama serve\n```",
            parse_mode="Markdown",
        )


# ─────────────────────────────────────────────────────────────
# /history
# ─────────────────────────────────────────────────────────────
async def cmd_history(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    history = user_history.get(user_id, [])

    if not history:
        await update.message.reply_text(
            "📭 No history yet — use `/ask` to get started!", parse_mode="Markdown"
        )
        return

    lines = "\n".join(f"{i}. {q}" for i, q in enumerate(history, 1))
    await update.message.reply_text(
        f"*🕐 Your recent questions:*\n{lines}", parse_mode="Markdown"
    )


# ─────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────
def main() -> None:
    if BOT_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN_HERE":
        print(
            "\n⚠️  ERROR: Please set your Telegram Bot Token in app.py.\n"
            "  1. Open Telegram and search for @BotFather\n"
            "  2. Send /newbot, follow the steps\n"
            "  3. Copy the token and paste it in BOT_TOKEN in app.py\n"
        )
        return

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start",   cmd_start))
    app.add_handler(CommandHandler("help",    cmd_help))
    app.add_handler(CommandHandler("ask",     cmd_ask))
    app.add_handler(CommandHandler("history", cmd_history))

    print("Bot is running! Send messages on Telegram. Press Ctrl+C to stop.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
