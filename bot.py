# bot.py — French Learning Coach with full persistent memory

import os
import logging
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
from telegram.constants import ParseMode

import database as db
import content as ct
import llm

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "8745638145:AAF9Fr2yWxBEYVdjMy_BCzFDGsM_nLvc8xo")


# ─── Safe send helpers ────────────────────────────────────────────────────────

async def safe_send(update_or_message, text: str, reply_markup=None, parse_mode=ParseMode.MARKDOWN):
    """Send a message, falling back to plain text if markdown parsing fails."""
    # Determine if this is an Update or a message object
    if hasattr(update_or_message, 'message'):
        send_fn = update_or_message.message.reply_text
    else:
        send_fn = update_or_message.reply_text

    try:
        return await send_fn(text, parse_mode=parse_mode, reply_markup=reply_markup)
    except Exception:
        try:
            return await send_fn(text, parse_mode=None, reply_markup=reply_markup)
        except Exception as e:
            logger.error(f"Failed to send message: {e}")
            return await send_fn("⚠️ Could not display the response. Please try again.", reply_markup=reply_markup)


async def safe_bot_send(bot, chat_id: int, text: str, reply_markup=None, parse_mode=ParseMode.MARKDOWN):
    """Send a message via bot object, falling back to plain text if markdown fails."""
    try:
        return await bot.send_message(chat_id=chat_id, text=text, parse_mode=parse_mode, reply_markup=reply_markup)
    except Exception:
        try:
            return await bot.send_message(chat_id=chat_id, text=text, parse_mode=None, reply_markup=reply_markup)
        except Exception as e:
            logger.error(f"Failed to send bot message: {e}")
            return await bot.send_message(chat_id=chat_id, text="⚠️ Could not display the response. Please try again.")


async def safe_edit(query, text: str, reply_markup=None, parse_mode=ParseMode.MARKDOWN):
    """Edit a message, falling back to plain text if markdown fails."""
    try:
        return await query.edit_message_text(text, parse_mode=parse_mode, reply_markup=reply_markup)
    except Exception:
        try:
            return await query.edit_message_text(text, parse_mode=None, reply_markup=reply_markup)
        except Exception as e:
            logger.error(f"Failed to edit message: {e}")


# ─── Helpers ──────────────────────────────────────────────────────────────────

def get_level_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("A1 — Beginner", callback_data="level_A1"),
            InlineKeyboardButton("A2 — Elementary", callback_data="level_A2"),
        ],
        [
            InlineKeyboardButton("B1 — Intermediate", callback_data="level_B1"),
            InlineKeyboardButton("B2 — Upper-Intermediate", callback_data="level_B2"),
        ],
        [InlineKeyboardButton("C1 — Advanced", callback_data="level_C1")],
    ])


def get_topics_level_filter_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("A1", callback_data="topics_level_A1"),
            InlineKeyboardButton("A2", callback_data="topics_level_A2"),
            InlineKeyboardButton("B1", callback_data="topics_level_B1"),
        ],
        [
            InlineKeyboardButton("B2", callback_data="topics_level_B2"),
            InlineKeyboardButton("C1", callback_data="topics_level_C1"),
        ],
        [InlineKeyboardButton("📚 All Topics", callback_data="topics_level_ALL")],
    ])


def get_topic_keyboard(level: str = None):
    keyboard = []
    levels_to_show = [level] if level else ct.LEVELS
    for lvl in levels_to_show:
        for lesson in ct.get_lessons_for_level(lvl):
            label = f"[{lesson['level']}] {lesson['title']}"
            keyboard.append([InlineKeyboardButton(label, callback_data=f"topic_{lesson['id']}")])
    keyboard.append([InlineKeyboardButton("🔙 Back", callback_data="topics_back")])
    return InlineKeyboardMarkup(keyboard)


def get_or_create_user(user_id: int, tg_user):
    user = db.get_user(user_id)
    if not user:
        username = tg_user.username or ""
        first_name = tg_user.first_name or "Student"
        db.create_user(user_id, username, first_name)
        user = db.get_user(user_id)
    return user


def get_current_lesson(user: dict):
    lesson = ct.get_lesson_by_id(user["current_lesson_id"])
    if not lesson:
        lesson = ct.get_first_lesson(user["level"])
    return lesson


# ─── Commands ─────────────────────────────────────────────────────────────────

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_user = update.effective_user
    user_id = tg_user.id
    first_name = tg_user.first_name or "Student"

    user = db.get_user(user_id)

    if user:
        db.update_user(user_id)
        lesson = get_current_lesson(user)
        topics = db.get_topics_practiced(user_id)
        topics_str = ", ".join([t["lesson_title"] for t in topics[:3]]) if topics else "None yet"

        await safe_send(update,
            f"👋 Welcome back, {first_name}!\n\n"
            f"🎯 Level: {user['level']}\n"
            f"📚 Current lesson: {lesson['title'] if lesson else 'None'}\n"
            f"⭐ Score: {user['score']} pts | Exercises done: {user['exercises_done']}\n"
            f"🗂 Topics practiced: {topics_str}\n\n"
            f"What would you like to do?\n"
            f"• /lesson — View current lesson\n"
            f"• /practice — Practice current lesson\n"
            f"• /topics — Browse and pick any topic\n"
            f"• /test — TCF-style mini test\n"
            f"• /history — Your learning history\n"
            f"• /setlevel — Change level",
            parse_mode=None
        )
    else:
        db.create_user(user_id, tg_user.username or "", first_name)
        db.append_conversation(user_id, "system", f"User {first_name} started the bot for the first time.")
        await safe_send(update,
            f"🇫🇷 Bonjour {first_name}! Welcome to your French Learning Coach!\n\n"
            f"I will help you prepare for the TCF Canada exam with:\n"
            f"📚 Structured lessons from A1 to C1\n"
            f"✏️ Dynamic exercises generated just for you\n"
            f"🎯 TCF-style tests\n"
            f"💬 Personalized feedback that remembers your history\n\n"
            f"To get started, please choose your current French level:",
            reply_markup=get_level_keyboard(),
            parse_mode=None
        )


async def setlevel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await safe_send(update, "📊 Choose your French level:", reply_markup=get_level_keyboard())


async def lesson_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_user = update.effective_user
    user = get_or_create_user(tg_user.id, tg_user)
    lesson = get_current_lesson(user)

    if not lesson:
        await safe_send(update, "No lesson found. Use /setlevel to set your level.")
        return

    text = ct.format_lesson(lesson)
    keyboard = [
        [
            InlineKeyboardButton("✏️ Practice", callback_data="action_practice"),
            InlineKeyboardButton("🎯 Test", callback_data="action_test"),
            InlineKeyboardButton("➡️ Next", callback_data="action_next_lesson"),
        ],
        [InlineKeyboardButton("📋 Browse all topics", callback_data="topics_browse")],
    ]
    await safe_send(update, text, reply_markup=InlineKeyboardMarkup(keyboard))


async def topics_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_user = update.effective_user
    get_or_create_user(tg_user.id, tg_user)
    await safe_send(update,
        "📚 *Browse Topics*\n\nChoose a level to filter, or view all:",
        reply_markup=get_topics_level_filter_keyboard()
    )


async def practice_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_user = update.effective_user
    user = get_or_create_user(tg_user.id, tg_user)
    lesson = get_current_lesson(user)

    if not lesson:
        await safe_send(update, "Please set your level first with /setlevel")
        return

    await safe_send(update,
        f"✏️ Generating exercises for *{lesson['title']}*...\nPlease wait a moment..."
    )

    memory = db.get_user_memory_summary(tg_user.id)
    exercises = llm.generate_exercises(lesson, user["level"], memory_summary=memory)

    db.update_user(tg_user.id, state="awaiting_answers")
    db.append_conversation(tg_user.id, "assistant", exercises)
    db.log_topic_practiced(tg_user.id, lesson["id"], lesson["title"], lesson["level"])

    context.user_data["last_exercise"] = exercises
    context.user_data["last_lesson"] = lesson

    await safe_send(update, f"📝 Exercises — {lesson['title']}\n\n{exercises}")


async def test_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_user = update.effective_user
    user = get_or_create_user(tg_user.id, tg_user)
    lesson = get_current_lesson(user)

    if not lesson:
        await safe_send(update, "Please set your level first with /setlevel")
        return

    await safe_send(update,
        f"🎯 Generating TCF-style test for level *{user['level']}*...\nPlease wait..."
    )

    memory = db.get_user_memory_summary(tg_user.id)
    test = llm.generate_tcf_test(user["level"], lesson, memory_summary=memory)

    db.update_user(tg_user.id, state="awaiting_test_answers")
    db.append_conversation(tg_user.id, "assistant", test)

    context.user_data["last_test"] = test
    context.user_data["last_lesson"] = lesson

    await safe_send(update, f"🎯 TCF Canada Mini-Test — Level {user['level']}\n\n{test}")


async def history_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_user = update.effective_user
    user = get_or_create_user(tg_user.id, tg_user)

    topics = db.get_topics_practiced(tg_user.id)
    exercises = db.get_exercise_history(tg_user.id, limit=5)
    tests = db.get_test_history(tg_user.id, limit=3)

    text = f"📖 Your Learning History\n\n"
    text += f"🎯 Level: {user['level']} | ⭐ Score: {user['score']} | ✏️ Exercises: {user['exercises_done']}\n\n"

    if topics:
        text += "Topics Practiced:\n"
        for t in topics[:8]:
            text += f"  • [{t['level']}] {t['lesson_title']} (x{t['times_practiced']})\n"
        text += "\n"

    if exercises:
        text += "Recent Exercise Feedback:\n"
        for ex in exercises[:3]:
            text += f"  • {ex['lesson_title']}: {ex['feedback'][:80]}...\n"
        text += "\n"

    if tests:
        text += "Recent Tests:\n"
        for t in tests:
            text += f"  • [{t['level']}] {t['lesson_title']} — {t['timestamp'][:10]}\n"

    if not topics and not exercises and not tests:
        text += "No history yet! Use /practice or /test to get started."

    await safe_send(update, text, parse_mode=None)


async def progress_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_user = update.effective_user
    user = get_or_create_user(tg_user.id, tg_user)
    lesson = get_current_lesson(user)

    await safe_send(update,
        f"📊 Your Progress\n\n"
        f"👤 {tg_user.first_name}\n"
        f"🎯 Level: {user['level']}\n"
        f"📚 Current lesson: {lesson['title'] if lesson else 'N/A'}\n"
        f"⭐ Score: {user['score']} points\n"
        f"✏️ Exercises completed: {user['exercises_done']}\n"
        f"📅 Member since: {user.get('created_at', 'N/A')[:10]}\n\n"
        f"Keep it up! 💪",
        parse_mode=None
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await safe_send(update,
        "🇫🇷 French Learning Coach — Commands\n\n"
        "/start — Welcome and overview\n"
        "/lesson — View your current lesson\n"
        "/practice — Exercises for current lesson\n"
        "/topics — Browse and practice any specific topic\n"
        "/test — TCF-style mini test\n"
        "/history — View your full learning history\n"
        "/setlevel — Change your French level\n"
        "/progress — View your score and progress\n"
        "/help — Show this help message\n\n"
        "💬 You can also just chat with me — ask anything about French!\n"
        "🧠 I remember everything you've done to personalize your coaching.",
        parse_mode=None
    )


# ─── Callback Handler ─────────────────────────────────────────────────────────

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    tg_user = query.from_user
    user_id = tg_user.id
    data = query.data

    # Level selection
    if data.startswith("level_"):
        level = data[6:]
        if level in ct.LEVELS:
            first_lesson = ct.get_first_lesson(level)
            lesson_id = first_lesson["id"] if first_lesson else f"{level}_01"
            db.update_user(user_id, level=level, current_lesson_id=lesson_id, state="idle")
            db.append_conversation(user_id, "system", f"User set level to {level}.")
            level_desc = ct.LEVEL_DESCRIPTIONS.get(level, "")
            await safe_edit(query,
                f"✅ Level set to {level} — {level_desc}\n\n"
                f"First lesson: {first_lesson['title'] if first_lesson else 'Coming soon'}\n\n"
                f"• /lesson — View lesson\n"
                f"• /topics — Browse all topics\n"
                f"• /practice — Start practicing\n"
                f"• /test — Take a test",
                parse_mode=None
            )
        return

    if data == "topics_browse":
        await safe_edit(query,
            "📚 Browse Topics\n\nChoose a level to filter, or view all:",
            reply_markup=get_topics_level_filter_keyboard(),
            parse_mode=None
        )
        return

    if data.startswith("topics_level_"):
        chosen = data[len("topics_level_"):]
        level_filter = None if chosen == "ALL" else chosen
        title = f"📚 Topics — Level {chosen}\n\nSelect a topic:" if chosen != "ALL" else "📚 All Topics\n\nSelect a topic:"
        await safe_edit(query, title, reply_markup=get_topic_keyboard(level_filter), parse_mode=None)
        return

    if data == "topics_back":
        await safe_edit(query,
            "📚 Browse Topics\n\nChoose a level to filter, or view all:",
            reply_markup=get_topics_level_filter_keyboard(),
            parse_mode=None
        )
        return

    if data.startswith("topic_"):
        lesson_id = data[6:]
        lesson = ct.get_lesson_by_id(lesson_id)
        if not lesson:
            await safe_edit(query, "Sorry, lesson not found.", parse_mode=None)
            return
        db.update_user(user_id, current_lesson_id=lesson_id, level=lesson["level"])
        db.append_conversation(user_id, "system", f"User selected topic: {lesson['title']} ({lesson['level']})")
        text = ct.format_lesson(lesson)
        keyboard = [
            [
                InlineKeyboardButton("✏️ Practice this topic", callback_data="action_practice"),
                InlineKeyboardButton("🎯 Test on this topic", callback_data="action_test"),
            ],
            [InlineKeyboardButton("🔙 Back to topics", callback_data="topics_browse")],
        ]
        await safe_edit(query, text, reply_markup=InlineKeyboardMarkup(keyboard))
        return

    if data == "action_practice":
        user = get_or_create_user(user_id, tg_user)
        lesson = get_current_lesson(user)
        await safe_edit(query, f"✏️ Generating exercises for {lesson['title']}...", parse_mode=None)

        memory = db.get_user_memory_summary(user_id)
        exercises = llm.generate_exercises(lesson, user["level"], memory_summary=memory)
        db.update_user(user_id, state="awaiting_answers")
        db.append_conversation(user_id, "assistant", exercises)
        db.log_topic_practiced(user_id, lesson["id"], lesson["title"], lesson["level"])
        context.user_data["last_exercise"] = exercises
        context.user_data["last_lesson"] = lesson

        await safe_bot_send(
            context.bot,
            query.message.chat_id,
            f"📝 Exercises — {lesson['title']}\n\n{exercises}",
            parse_mode=None
        )
        return

    if data == "action_test":
        user = get_or_create_user(user_id, tg_user)
        lesson = get_current_lesson(user)
        await safe_edit(query, f"🎯 Generating TCF-style test for {lesson['title']}...", parse_mode=None)

        memory = db.get_user_memory_summary(user_id)
        test = llm.generate_tcf_test(user["level"], lesson, memory_summary=memory)
        db.update_user(user_id, state="awaiting_test_answers")
        db.append_conversation(user_id, "assistant", test)
        context.user_data["last_test"] = test
        context.user_data["last_lesson"] = lesson

        await safe_bot_send(
            context.bot,
            query.message.chat_id,
            f"🎯 TCF Mini-Test — {lesson['title']}\n\n{test}",
            parse_mode=None
        )
        return

    if data == "action_next_lesson":
        user = get_or_create_user(user_id, tg_user)
        current_lesson = get_current_lesson(user)
        next_lesson = ct.get_next_lesson(current_lesson["id"]) if current_lesson else None
        if next_lesson:
            db.update_user(user_id, current_lesson_id=next_lesson["id"], level=next_lesson["level"])
            db.append_conversation(user_id, "system", f"User moved to next lesson: {next_lesson['title']}")
            text = ct.format_lesson(next_lesson)
            keyboard = [
                [
                    InlineKeyboardButton("✏️ Practice", callback_data="action_practice"),
                    InlineKeyboardButton("🎯 Test", callback_data="action_test"),
                    InlineKeyboardButton("➡️ Next", callback_data="action_next_lesson"),
                ],
                [InlineKeyboardButton("📋 Browse all topics", callback_data="topics_browse")]
            ]
            await safe_edit(query, text, reply_markup=InlineKeyboardMarkup(keyboard))
        else:
            await safe_edit(query,
                "🎉 You've completed all lessons! Use /test or /setlevel to advance.",
                parse_mode=None
            )
        return


# ─── Message Handler ──────────────────────────────────────────────────────────

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_user = update.effective_user
    user_id = tg_user.id
    user_text = update.message.text

    user = get_or_create_user(user_id, tg_user)
    lesson = get_current_lesson(user)

    if not lesson:
        await safe_send(update, "Please set your level first! Use /setlevel",
                        reply_markup=get_level_keyboard(), parse_mode=None)
        return

    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    state = user.get("state", "idle")
    db.append_conversation(user_id, "user", user_text)

    history = db.get_conversation_history(user_id, limit=20)
    memory = db.get_user_memory_summary(user_id)

    if state in ("awaiting_answers", "awaiting_test_answers"):
        response = llm.correct_answers(user_text, lesson, user["level"], history, memory)

        last_lesson = context.user_data.get("last_lesson", lesson)
        if state == "awaiting_answers":
            last_exercise = context.user_data.get("last_exercise", "")
            db.log_exercise(
                user_id, last_lesson["id"], last_lesson["title"], last_lesson["level"],
                last_exercise, user_text, response, score=1
            )
        else:
            last_test = context.user_data.get("last_test", "")
            db.log_test(
                user_id, last_lesson["id"], last_lesson["title"], last_lesson["level"],
                last_test, user_text, response
            )

        db.update_user(user_id, state="idle")
        db.increment_score(user_id, 1)
    else:
        response = llm.free_chat(user_text, lesson, user["level"], history, memory)

    db.append_conversation(user_id, "assistant", response)
    await safe_send(update, response, parse_mode=None)


# ─── Main ─────────────────────────────────────────────────────────────────────

async def post_init(application: Application):
    """Run after bot starts — set command menu so users see it immediately."""
    await application.bot.set_my_commands([
        ("start", "Welcome and overview"),
        ("lesson", "View your current lesson"),
        ("practice", "Do exercises for current lesson"),
        ("topics", "Browse and practice any topic"),
        ("test", "TCF-style mini test"),
        ("history", "Your learning history"),
        ("setlevel", "Change your French level"),
        ("progress", "View your score and progress"),
        ("help", "Show all commands"),
    ])
    logger.info("Bot command menu set successfully.")


# ─── Health check server for Render ───────────────────────────────────────────

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(b'French Coach Bot is running!')
    def log_message(self, format, *args):
        pass  # Suppress health check logs

def start_health_server():
    port = int(os.environ.get('PORT', 10000))
    server = HTTPServer(('0.0.0.0', port), HealthHandler)
    logger.info(f'Health check server running on port {port}')
    server.serve_forever()


def keep_alive_pinger():
    """Ping our own health endpoint every 4 minutes to prevent Render from spinning down."""
    import time
    import urllib.request
    url = os.environ.get('RENDER_EXTERNAL_URL', 'https://french-coach-bot-v2.onrender.com')
    while True:
        time.sleep(240)  # 4 minutes
        try:
            urllib.request.urlopen(url, timeout=10)
            logger.info('Keep-alive ping sent successfully.')
        except Exception as e:
            logger.warning(f'Keep-alive ping failed: {e}')


def main():
    try:
        # Start health check server in background thread (keeps Render happy)
        health_thread = threading.Thread(target=start_health_server, daemon=True)
        health_thread.start()
        logger.info("Health check server thread started.")

        # Start keep-alive pinger to prevent Render spin-down
        ping_thread = threading.Thread(target=keep_alive_pinger, daemon=True)
        ping_thread.start()
        logger.info("Keep-alive pinger thread started.")

        import time
        time.sleep(1)  # Give health server a moment to bind

        db.init_db()
        db._ensure_unique_topic_constraint()
        logger.info("Database initialized.")

        app = Application.builder().token(BOT_TOKEN).post_init(post_init).build()

        app.add_handler(CommandHandler("start", start_command))
        app.add_handler(CommandHandler("lesson", lesson_command))
        app.add_handler(CommandHandler("practice", practice_command))
        app.add_handler(CommandHandler("topics", topics_command))
        app.add_handler(CommandHandler("test", test_command))
        app.add_handler(CommandHandler("history", history_command))
        app.add_handler(CommandHandler("setlevel", setlevel_command))
        app.add_handler(CommandHandler("progress", progress_command))
        app.add_handler(CommandHandler("help", help_command))
        app.add_handler(CallbackQueryHandler(button_callback))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

        logger.info("🇫🇷 French Learning Coach bot starting...")
        app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        # Keep the health server alive so Render doesn't kill the container
        import time
        while True:
            time.sleep(60)


if __name__ == "__main__":
    main()
