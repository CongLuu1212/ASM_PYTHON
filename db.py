import os
import mysql.connector
from mysql.connector import Error

try:
    from config import DB_CONFIG
except Exception:
    DB_CONFIG = None


def get_connection():
    if DB_CONFIG is None:
        raise RuntimeError('Please create config.py from config_example.py and set DB_CONFIG')
    return mysql.connector.connect(**DB_CONFIG)


def init_db(sql_file_path=None):
    if sql_file_path is None:
        sql_file_path = os.path.join(os.path.dirname(__file__), 'models.sql')
    with open(sql_file_path, 'r', encoding='utf-8') as f:
        sql = f.read()
    # Split on ; that are at statement end. Simple approach.
    conn = get_connection()
    try:
        cursor = conn.cursor()
        for stmt in sql.split(';'):
            s = stmt.strip()
            if not s:
                continue
            cursor.execute(s)
        conn.commit()
    finally:
        cursor.close()
        conn.close()


def list_categories():
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute('SELECT id, name FROM categories ORDER BY id')
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()


def add_source(source_name, url, category_id=None):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute('INSERT INTO sources (source_name, url, category_id) VALUES (%s,%s,%s)',
                    (source_name, url, category_id))
        conn.commit()
        return cur.lastrowid
    finally:
        cur.close()
        conn.close()


def update_source(source_id, source_name, url, category_id):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute('UPDATE sources SET source_name=%s, url=%s, category_id=%s WHERE id=%s',
                    (source_name, url, category_id, source_id))
        conn.commit()
    finally:
        cur.close()
        conn.close()


def delete_source(source_id):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute('DELETE FROM sources WHERE id=%s', (source_id,))
        conn.commit()
    finally:
        cur.close()
        conn.close()


def list_sources():
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute('SELECT s.id, s.source_name, s.url, s.category_id, c.name as category_name FROM sources s LEFT JOIN categories c ON s.category_id=c.id ORDER BY s.id')
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()


def insert_article_if_not_exists(source_id, category_id, title, url):
    conn = get_connection()
    try:
        cur = conn.cursor()
        try:
            cur.execute('INSERT INTO articles (source_id, category_id, title, url, status) VALUES (%s,%s,%s,%s,0)',
                        (source_id, category_id, title, url))
            conn.commit()
            return cur.lastrowid
        except mysql.connector.IntegrityError:
            # URL already exists due to UNIQUE constraint
            return None
    finally:
        cur.close()
        conn.close()


def get_articles_page(page=1, per_page=10):
    offset = (page - 1) * per_page
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute('SELECT a.id, a.title, a.url, a.status, a.created_at, s.source_name, c.name as category_name FROM articles a LEFT JOIN sources s ON a.source_id=s.id LEFT JOIN categories c ON a.category_id=c.id ORDER BY a.created_at DESC LIMIT %s OFFSET %s',
                    (per_page, offset))
        rows = cur.fetchall()
        # total count
        cur.execute('SELECT COUNT(*) as cnt FROM articles')
        total_row = cur.fetchone()
        total = total_row['cnt'] if isinstance(total_row, dict) else total_row[0]
        return rows, total
    finally:
        cur.close()
        conn.close()


def get_pending_articles(limit=50):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute('SELECT id, url FROM articles WHERE status=0 LIMIT %s', (limit,))
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()


def update_article_content(article_id, summary, content):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute('UPDATE articles SET summary=%s, content=%s, status=1 WHERE id=%s', (summary, content, article_id))
        conn.commit()
    finally:
        cur.close()
        conn.close()
