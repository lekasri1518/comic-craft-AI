import sqlite3, json
from datetime import datetime, timezone
from .config import DB_PATH

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            genre TEXT,
            data TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )''')

def save_project(data, project_id=None):
    now = datetime.now(timezone.utc).isoformat()
    payload = json.dumps(data, ensure_ascii=False)
    with connect() as con:
        if project_id:
            con.execute("UPDATE projects SET title=?, genre=?, data=?, updated_at=? WHERE id=?",
                        (data.get("title","Untitled Comic"), data.get("genre","Fantasy"), payload, now, project_id))
            return project_id
        cur = con.execute("INSERT INTO projects(title,genre,data,created_at,updated_at) VALUES(?,?,?,?,?)",
                          (data.get("title","Untitled Comic"), data.get("genre","Fantasy"), payload, now, now))
        return cur.lastrowid

def list_projects():
    with connect() as con:
        rows = con.execute("SELECT id,title,genre,created_at,updated_at FROM projects ORDER BY updated_at DESC").fetchall()
        return [dict(r) for r in rows]

def get_project(pid):
    with connect() as con:
        row = con.execute("SELECT * FROM projects WHERE id=?", (pid,)).fetchone()
        if not row: return None
        item = dict(row); item["data"] = json.loads(item["data"])
        return item
