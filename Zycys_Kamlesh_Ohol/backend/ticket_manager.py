# import sqlite3
# from pathlib import Path
# from datetime import datetime, timezone

# DB = Path(__file__).resolve().parents[1] / "database" / "helpdesk.db"

# def _connect():
#     DB.parent.mkdir(exist_ok=True)
#     conn = sqlite3.connect(DB)
#     conn.row_factory = sqlite3.Row
#     return conn

# def init_db():
#     with _connect() as c:
#         c.executescript("""
#         CREATE TABLE IF NOT EXISTS conversations(
#           id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, message TEXT,
#           category TEXT, priority TEXT, outcome TEXT, article_id TEXT,
#           ticket_id TEXT, reason TEXT, created_at TEXT
#         );
#         CREATE TABLE IF NOT EXISTS tickets(
#           id INTEGER PRIMARY KEY AUTOINCREMENT, ticket_id TEXT UNIQUE,
#           username TEXT, category TEXT, priority TEXT, summary TEXT,
#           idempotency_key TEXT UNIQUE, status TEXT, created_at TEXT
#         );
#         CREATE TABLE IF NOT EXISTS audit(
#           id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id INTEGER,
#           actor TEXT, action TEXT, reason TEXT, created_at TEXT
#         );
#         """)

# def create_ticket(username, category, priority, summary, idempotency_key):
#     # Idempotency makes retry after a timeout safe: same key returns same ticket.
#     with _connect() as c:
#         row = c.execute("SELECT ticket_id FROM tickets WHERE idempotency_key=?", (idempotency_key,)).fetchone()
#         if row:
#             return row["ticket_id"]
#         count = c.execute("SELECT COUNT(*) n FROM tickets").fetchone()["n"] + 1043
#         ticket_id = f"INC-{count}"
#         c.execute("""INSERT INTO tickets(ticket_id,username,category,priority,summary,idempotency_key,status,created_at)
#                      VALUES(?,?,?,?,?,?,?,?)""",
#                   (ticket_id, username, category, priority, summary[:240], idempotency_key, "Open", datetime.now(timezone.utc).isoformat()))
#         return ticket_id

# def save_conversation(username, message, category, priority, outcome, article_id=None, ticket_id=None, reason=""):
#     with _connect() as c:
#         cur = c.execute("""INSERT INTO conversations(username,message,category,priority,outcome,article_id,ticket_id,reason,created_at)
#                            VALUES(?,?,?,?,?,?,?,?,?)""",
#                         (username, message, category, priority, outcome, article_id, ticket_id, reason, datetime.now(timezone.utc).isoformat()))
#         return cur.lastrowid

# def add_audit(conversation_id, actor, action, reason):
#     with _connect() as c:
#         c.execute("INSERT INTO audit(conversation_id,actor,action,reason,created_at) VALUES(?,?,?,?,?)",
#                   (conversation_id, actor, action, reason, datetime.now(timezone.utc).isoformat()))

# def get_conversations():
#     with _connect() as c:
#         return [dict(r) for r in c.execute("SELECT * FROM conversations ORDER BY id DESC").fetchall()]

# def get_tickets():
#     with _connect() as c:
#         return [dict(r) for r in c.execute("SELECT * FROM tickets ORDER BY id DESC").fetchall()]

# def get_audit():
#     with _connect() as c:
#         return [dict(r) for r in c.execute("SELECT * FROM audit ORDER BY id DESC").fetchall()]

# def override_conversation(conversation_id, category, priority, outcome, reason):
#     with _connect() as c:
#         c.execute("UPDATE conversations SET category=?,priority=?,outcome=?,reason=? WHERE id=?",
#                   (category, priority, outcome, "Human override: " + reason, conversation_id))
#     add_audit(conversation_id, "human_agent", "override", reason)

import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB = Path(__file__).resolve().parents[1] / "database" / "helpdesk.db"


def _connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with _connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS conversations(
          id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, message TEXT,
          category TEXT, priority TEXT, outcome TEXT, article_id TEXT,
          ticket_id TEXT, reason TEXT, created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS tickets(
          id INTEGER PRIMARY KEY AUTOINCREMENT, ticket_id TEXT UNIQUE,
          username TEXT, category TEXT, priority TEXT, summary TEXT,
          idempotency_key TEXT UNIQUE, status TEXT, created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS audit(
          id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id INTEGER,
          actor TEXT, action TEXT, reason TEXT, created_at TEXT
        );
        """)


def create_ticket(username, category, priority, summary, idempotency_key):
    # A repeated request with the same key returns the original ticket.
    with _connect() as c:
        row = c.execute(
            "SELECT ticket_id FROM tickets WHERE idempotency_key=?",
            (idempotency_key,)
        ).fetchone()
        if row:
            return row["ticket_id"]

        count = c.execute("SELECT COUNT(*) n FROM tickets").fetchone()["n"] + 1043
        ticket_id = f"INC-{count}"
        c.execute(
            """INSERT INTO tickets
               (ticket_id, username, category, priority, summary,
                idempotency_key, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                ticket_id, username, category, priority, summary[:240],
                idempotency_key, "Open",
                datetime.now(timezone.utc).isoformat()
            )
        )
        return ticket_id


def save_conversation(username, message, category, priority, outcome,
                      article_id=None, ticket_id=None, reason=""):
    with _connect() as c:
        cur = c.execute(
            """INSERT INTO conversations
               (username, message, category, priority, outcome,
                article_id, ticket_id, reason, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                username, message, category, priority, outcome,
                article_id, ticket_id, reason,
                datetime.now(timezone.utc).isoformat()
            )
        )
        return cur.lastrowid


def add_audit(conversation_id, actor, action, reason):
    with _connect() as c:
        c.execute(
            """INSERT INTO audit
               (conversation_id, actor, action, reason, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (
                conversation_id, actor, action, reason,
                datetime.now(timezone.utc).isoformat()
            )
        )


def get_conversations():
    with _connect() as c:
        return [
            dict(r) for r in
            c.execute("SELECT * FROM conversations ORDER BY id DESC").fetchall()
        ]


def get_tickets():
    with _connect() as c:
        return [
            dict(r) for r in
            c.execute("SELECT * FROM tickets ORDER BY id DESC").fetchall()
        ]


def get_audit():
    with _connect() as c:
        return [
            dict(r) for r in
            c.execute("SELECT * FROM audit ORDER BY id DESC").fetchall()
        ]


def override_conversation(conversation_id, category, priority, outcome, reason):
    with _connect() as c:
        c.execute(
            "UPDATE conversations SET category=?, priority=?, outcome=?, reason=? WHERE id=?",
            (category, priority, outcome, "Human override: " + reason, conversation_id)
        )
    add_audit(conversation_id, "human_agent", "override", reason)
