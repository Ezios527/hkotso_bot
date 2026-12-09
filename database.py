import sqlite3
from pathlib import Path
DB = Path(__file__).with_name('schedule.db')

def init_db():
    with sqlite3.connect(DB) as db:
        db.execute('CREATE TABLE IF NOT EXISTS users (chat_id INTEGER PRIMARY KEY)')
        db.execute('CREATE TABLE IF NOT EXISTS files (hash TEXT PRIMARY KEY)')
        db.execute('CREATE TABLE IF NOT EXISTS deliveries (chat_id INTEGER, hash TEXT, PRIMARY KEY(chat_id, hash))')

def add_user(chat_id):
    with sqlite3.connect(DB) as db:
        db.execute('INSERT OR IGNORE INTO users VALUES (?)', (chat_id,))

def remove_user(chat_id):
    with sqlite3.connect(DB) as db:
        db.execute('DELETE FROM users WHERE chat_id=?', (chat_id,))

def get_users():
    with sqlite3.connect(DB) as db:
        return [r[0] for r in db.execute('SELECT chat_id FROM users')]

def is_known(h):
    with sqlite3.connect(DB) as db:
        return db.execute('SELECT 1 FROM files WHERE hash=?', (h,)).fetchone() is not None

def save_file(h):
    with sqlite3.connect(DB) as db:
        db.execute('INSERT OR IGNORE INTO files VALUES (?)', (h,))

def delivered(chat_id, h):
    with sqlite3.connect(DB) as db:
        return db.execute('SELECT 1 FROM deliveries WHERE chat_id=? AND hash=?', (chat_id,h)).fetchone() is not None

def mark_delivered(chat_id,h):
    with sqlite3.connect(DB) as db:
        db.execute('INSERT OR IGNORE INTO deliveries VALUES (?,?)', (chat_id,h))
