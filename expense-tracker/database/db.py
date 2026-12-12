import os
import sqlite3

from werkzeug.security import generate_password_hash

# expense_tracker.db lives in the project root (already listed in .gitignore)
DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "expense_tracker.db",
)


def get_db():
    """Return a SQLite connection with dict-style rows and foreign keys enforced."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all tables if they do not already exist."""
    conn = get_db()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                name          TEXT    NOT NULL,
                email         TEXT    NOT NULL UNIQUE,
                password_hash TEXT    NOT NULL,
                created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS expenses (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER NOT NULL,
                amount      REAL    NOT NULL CHECK (amount > 0),
                category    TEXT    NOT NULL,
                date        TEXT    NOT NULL,           -- ISO format: YYYY-MM-DD
                description TEXT,
                created_at  TEXT    NOT NULL DEFAULT (datetime('now')),
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_expenses_user_date
                ON expenses (user_id, date);
            """
        )
        conn.commit()
    finally:
        conn.close()


def seed_db():
    """Insert a demo user and sample expenses. Safe to call more than once."""
    conn = get_db()
    try:
        if conn.execute("SELECT 1 FROM users LIMIT 1").fetchone():
            return  # already seeded / has real data

        cur = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            ("Demo User", "demo@example.com", generate_password_hash("demo1234")),
        )
        user_id = cur.lastrowid

        sample_expenses = [
            (user_id, 4500.00, "Bills",     "2026-03-01", "Electricity and internet"),
            (user_id, 1200.00, "Food",      "2026-03-03", "Groceries"),
            (user_id,  650.00, "Transport", "2026-03-05", "Metro card recharge"),
            (user_id, 2050.00, "Health",    "2026-03-08", "Pharmacy and checkup"),
            (user_id,  800.00, "Food",      "2026-03-12", "Dinner out"),
            (user_id, 1150.00, "Transport", "2026-03-15", "Cab rides"),
            (user_id, 1200.00, "Food",      "2026-03-20", "Weekly groceries"),
            (user_id,  900.00, "Other",     "2026-03-25", "Gift"),
        ]
        conn.executemany(
            "INSERT INTO expenses (user_id, amount, category, date, description) "
            "VALUES (?, ?, ?, ?, ?)",
            sample_expenses,
        )
        conn.commit()
    finally:
        conn.close()
