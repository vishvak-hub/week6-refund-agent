import json
import sqlite3
import time

DB_FILE = "agent.db"


def conn():
    c = sqlite3.connect(DB_FILE)
    c.row_factory = sqlite3.Row
    c.execute("""
        CREATE TABLE IF NOT EXISTS pending_actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT,
            user_id TEXT,
            tool TEXT,
            input_json TEXT,
            messages_json TEXT,
            ctx_json TEXT,
            step INTEGER,
            status TEXT,
            created_at REAL,
            decided_at REAL
        )
    """)
    return c


def create_pending(run_id, user_id, tool, args, messages, ctx, step):
    c = conn()
    cur = c.execute(
        "INSERT INTO pending_actions "
        "(run_id, user_id, tool, input_json, messages_json, ctx_json, step, status, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', ?)",
        (run_id, user_id, tool, json.dumps(args), json.dumps(messages),
         json.dumps(ctx, default=str), step, time.time()),
    )
    c.commit()
    pid = cur.lastrowid
    c.close()
    return pid


def list_pending(status="pending"):
    c = conn()
    rows = c.execute(
        "SELECT id, run_id, user_id, tool, input_json, status, created_at "
        "FROM pending_actions WHERE status = ? ORDER BY id",
        (status,),
    ).fetchall()
    c.close()
    out = []
    for r in rows:
        d = dict(r)
        d["input"] = json.loads(d.pop("input_json"))
        out.append(d)
    return out


def get_pending(pid):
    c = conn()
    row = c.execute("SELECT * FROM pending_actions WHERE id = ?", (pid,)).fetchone()
    c.close()
    return dict(row) if row else None


def set_status(pid, status):
    c = conn()
    c.execute("UPDATE pending_actions SET status = ?, decided_at = ? WHERE id = ?",
              (status, time.time(), pid))
    c.commit()
    c.close()