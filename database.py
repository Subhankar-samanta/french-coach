# database.py — Full persistent memory for all users

import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "french_bot.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    c = conn.cursor()

    # Core user profile
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            level TEXT DEFAULT 'A1',
            current_lesson_id TEXT DEFAULT 'A1_01',
            score INTEGER DEFAULT 0,
            exercises_done INTEGER DEFAULT 0,
            state TEXT DEFAULT 'idle',
            created_at TEXT DEFAULT (datetime('now')),
            last_seen TEXT DEFAULT (datetime('now'))
        )
    """)

    # Full conversation history (unlimited, all messages ever)
    c.execute("""
        CREATE TABLE IF NOT EXISTS conversation_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    # Exercise log — every exercise session
    c.execute("""
        CREATE TABLE IF NOT EXISTS exercise_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            lesson_id TEXT NOT NULL,
            lesson_title TEXT,
            level TEXT,
            exercise_content TEXT,
            user_answer TEXT,
            feedback TEXT,
            score_awarded INTEGER DEFAULT 0,
            timestamp TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    # Topics practiced by user
    c.execute("""
        CREATE TABLE IF NOT EXISTS topics_practiced (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            lesson_id TEXT NOT NULL,
            lesson_title TEXT,
            level TEXT,
            times_practiced INTEGER DEFAULT 1,
            last_practiced TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    # Test log — every test taken
    c.execute("""
        CREATE TABLE IF NOT EXISTS test_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            lesson_id TEXT NOT NULL,
            lesson_title TEXT,
            level TEXT,
            test_content TEXT,
            user_answer TEXT,
            feedback TEXT,
            timestamp TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    # Migration: add columns that may be missing in older databases
    _migrate(c)

    conn.commit()
    conn.close()


def _migrate(c):
    """Add any missing columns to existing tables."""
    from datetime import datetime
    now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
    c.execute('PRAGMA table_info(users)')
    existing = [row[1] for row in c.fetchall()]
    migrations = [
        ('last_seen', f'TEXT DEFAULT "{now}"'),
        ('first_name', 'TEXT DEFAULT ""'),
        ('created_at', f'TEXT DEFAULT "{now}"'),
    ]
    for col, definition in migrations:
        if col not in existing:
            try:
                c.execute(f'ALTER TABLE users ADD COLUMN {col} {definition}')
            except Exception:
                pass


# ─── User ────────────────────────────────────────────────────────────────────

def get_user(user_id: int):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None


def create_user(user_id: int, username: str, first_name: str = "", level: str = "A1", lesson_id: str = "A1_01"):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT OR IGNORE INTO users (user_id, username, first_name, level, current_lesson_id)
        VALUES (?, ?, ?, ?, ?)
    """, (user_id, username, first_name, level, lesson_id))
    conn.commit()
    conn.close()


def update_user(user_id: int, **kwargs):
    if not kwargs:
        return
    kwargs["last_seen"] = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    c = conn.cursor()
    set_clause = ", ".join(f"{k} = ?" for k in kwargs)
    values = list(kwargs.values()) + [user_id]
    c.execute(f"UPDATE users SET {set_clause} WHERE user_id = ?", values)
    conn.commit()
    conn.close()


def increment_score(user_id: int, points: int = 1):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "UPDATE users SET score = score + ?, exercises_done = exercises_done + 1 WHERE user_id = ?",
        (points, user_id)
    )
    conn.commit()
    conn.close()


# ─── Conversation History ─────────────────────────────────────────────────────

def append_conversation(user_id: int, role: str, content: str):
    """Save every message permanently."""
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO conversation_history (user_id, role, content) VALUES (?, ?, ?)",
        (user_id, role, content)
    )
    conn.commit()
    conn.close()


def get_conversation_history(user_id: int, limit: int = 20) -> list:
    """Retrieve the last N messages for LLM context."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT role, content FROM conversation_history
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT ?
    """, (user_id, limit))
    rows = c.fetchall()
    conn.close()
    # Return in chronological order
    return [{"role": r["role"], "content": r["content"]} for r in reversed(rows)]


def get_full_conversation_history(user_id: int) -> list:
    """Retrieve ALL messages ever for a user."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT role, content, timestamp FROM conversation_history
        WHERE user_id = ?
        ORDER BY id ASC
    """, (user_id,))
    rows = c.fetchall()
    conn.close()
    return [{"role": r["role"], "content": r["content"], "timestamp": r["timestamp"]} for r in rows]


# ─── Exercise Log ─────────────────────────────────────────────────────────────

def log_exercise(user_id: int, lesson_id: str, lesson_title: str, level: str,
                 exercise_content: str, user_answer: str, feedback: str, score: int = 1):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO exercise_log (user_id, lesson_id, lesson_title, level, exercise_content, user_answer, feedback, score_awarded)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, lesson_id, lesson_title, level, exercise_content, user_answer, feedback, score))
    conn.commit()
    conn.close()


def get_exercise_history(user_id: int, limit: int = 10) -> list:
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT lesson_title, level, user_answer, feedback, score_awarded, timestamp
        FROM exercise_log WHERE user_id = ?
        ORDER BY id DESC LIMIT ?
    """, (user_id, limit))
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── Topics Practiced ─────────────────────────────────────────────────────────

def log_topic_practiced(user_id: int, lesson_id: str, lesson_title: str, level: str):
    conn = get_connection()
    c = conn.cursor()
    # Upsert: increment if already practiced
    c.execute("""
        INSERT INTO topics_practiced (user_id, lesson_id, lesson_title, level)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(user_id, lesson_id) DO UPDATE SET
            times_practiced = times_practiced + 1,
            last_practiced = datetime('now')
    """, (user_id, lesson_id, lesson_title, level))
    conn.commit()
    conn.close()


# Add unique constraint for upsert to work
def _ensure_unique_topic_constraint():
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_user_lesson ON topics_practiced(user_id, lesson_id)")
        conn.commit()
    except Exception:
        pass
    conn.close()


def get_topics_practiced(user_id: int) -> list:
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT lesson_title, level, times_practiced, last_practiced
        FROM topics_practiced WHERE user_id = ?
        ORDER BY last_practiced DESC
    """, (user_id,))
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── Test Log ─────────────────────────────────────────────────────────────────

def log_test(user_id: int, lesson_id: str, lesson_title: str, level: str,
             test_content: str, user_answer: str, feedback: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO test_log (user_id, lesson_id, lesson_title, level, test_content, user_answer, feedback)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (user_id, lesson_id, lesson_title, level, test_content, user_answer, feedback))
    conn.commit()
    conn.close()


def get_test_history(user_id: int, limit: int = 5) -> list:
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT lesson_title, level, feedback, timestamp
        FROM test_log WHERE user_id = ?
        ORDER BY id DESC LIMIT ?
    """, (user_id, limit))
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── Memory Summary (for LLM context) ────────────────────────────────────────

def get_user_memory_summary(user_id: int) -> str:
    """Build a compact memory summary to inject into LLM prompts."""
    user = get_user(user_id)
    if not user:
        return ""

    topics = get_topics_practiced(user_id)
    exercises = get_exercise_history(user_id, limit=5)
    tests = get_test_history(user_id, limit=3)

    summary = f"[USER MEMORY]\n"
    summary += f"Level: {user['level']} | Score: {user['score']} pts | Exercises done: {user['exercises_done']}\n"
    summary += f"Current lesson: {user['current_lesson_id']}\n"

    if topics:
        summary += f"Topics practiced: {', '.join([t['lesson_title'] for t in topics[:5]])}\n"

    if exercises:
        summary += "Recent exercise feedback:\n"
        for ex in exercises[:3]:
            summary += f"  - [{ex['level']}] {ex['lesson_title']}: {ex['feedback'][:80]}...\n"

    if tests:
        summary += "Recent tests:\n"
        for t in tests[:2]:
            summary += f"  - [{t['level']}] {t['lesson_title']}: {t['feedback'][:80]}...\n"

    return summary
