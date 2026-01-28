import sqlite3
import hashlib
from datetime import datetime

DB_NAME = "news.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    # Stores hash of the URL to prevent duplicates
    cur.execute('''CREATE TABLE IF NOT EXISTS news 
                   (hash TEXT PRIMARY KEY, title TEXT, url TEXT, created_at DATETIME)''')
    conn.commit()
    conn.close()

def is_duplicate(url):
    news_hash = hashlib.md5(url.encode()).hexdigest()
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM news WHERE hash=?", (news_hash,))
    exists = cur.fetchone()
    conn.close()
    return exists is not None, news_hash

def save_news(news_hash, title, url):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("INSERT OR IGNORE INTO news VALUES (?, ?, ?, ?)", 
                (news_hash, title, url, datetime.now()))
    conn.commit()
    conn.close()