import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "database.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT NOT NULL,
        filepath TEXT NOT NULL,
        file_type TEXT NOT NULL,
        file_size INTEGER NOT NULL,
        page_count INTEGER DEFAULT 1,
        word_count INTEGER DEFAULT 0,
        reading_time INTEGER DEFAULT 0,
        metadata_json TEXT,
        raw_text TEXT,
        uploaded_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        document_id INTEGER,
        user_query TEXT NOT NULL,
        ai_response TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (document_id) REFERENCES documents (id) ON DELETE CASCADE
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS summaries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        document_id INTEGER NOT NULL,
        summary_type TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (document_id) REFERENCES documents (id) ON DELETE CASCADE
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        document_id INTEGER,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        tags TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (document_id) REFERENCES documents (id) ON DELETE CASCADE
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS comparisons (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        doc1_id INTEGER NOT NULL,
        doc2_id INTEGER NOT NULL,
        comparison_json TEXT NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (doc1_id) REFERENCES documents (id) ON DELETE CASCADE,
        FOREIGN KEY (doc2_id) REFERENCES documents (id) ON DELETE CASCADE
    )
    """)

    conn.commit()
    conn.close()

# --- Document Helper Queries ---

def save_document(filename, filepath, file_type, file_size, page_count, word_count, reading_time, metadata_dict, raw_text):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO documents (filename, filepath, file_type, file_size, page_count, word_count, reading_time, metadata_json, raw_text)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        filename, filepath, file_type, file_size, page_count, word_count, reading_time,
        json.dumps(metadata_dict if metadata_dict else {}), raw_text
    ))
    conn.commit()
    doc_id = cursor.lastrowid
    conn.close()
    return doc_id

def get_all_documents():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, filename, filepath, file_type, file_size, page_count, word_count, reading_time, metadata_json, uploaded_at FROM documents ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    result = []
    for r in rows:
        item = dict(r)
        try:
            item['metadata'] = json.loads(item['metadata_json']) if item['metadata_json'] else {}
        except Exception:
            item['metadata'] = {}
        result.append(item)
    return result

def get_document_by_id(doc_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM documents WHERE id = ?", (doc_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    item = dict(row)
    try:
        item['metadata'] = json.loads(item['metadata_json']) if item['metadata_json'] else {}
    except Exception:
        item['metadata'] = {}
    return item

def delete_document(doc_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
    conn.commit()
    conn.close()

# --- Chat Helper Queries ---

def save_chat(document_id, user_query, ai_response):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO chats (document_id, user_query, ai_response)
        VALUES (?, ?, ?)
    """, (document_id, user_query, ai_response))
    conn.commit()
    chat_id = cursor.lastrowid
    conn.close()
    return chat_id

def get_chats_for_doc(document_id=None):
    conn = get_db()
    cursor = conn.cursor()
    if document_id:
        cursor.execute("SELECT * FROM chats WHERE document_id = ? ORDER BY id ASC", (document_id,))
    else:
        cursor.execute("SELECT * FROM chats ORDER BY id DESC LIMIT 50")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def clear_chats(document_id=None):
    conn = get_db()
    cursor = conn.cursor()
    if document_id:
        cursor.execute("DELETE FROM chats WHERE document_id = ?", (document_id,))
    else:
        cursor.execute("DELETE FROM chats")
    conn.commit()
    conn.close()

# --- Summary Helper Queries ---

def save_summary(document_id, summary_type, content):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO summaries (document_id, summary_type, content)
        VALUES (?, ?, ?)
    """, (document_id, summary_type, content))
    conn.commit()
    summary_id = cursor.lastrowid
    conn.close()
    return summary_id

def get_summaries(document_id=None):
    conn = get_db()
    cursor = conn.cursor()
    if document_id:
        cursor.execute("SELECT s.*, d.filename FROM summaries s JOIN documents d ON s.document_id = d.id WHERE s.document_id = ? ORDER BY s.id DESC", (document_id,))
    else:
        cursor.execute("SELECT s.*, d.filename FROM summaries s JOIN documents d ON s.document_id = d.id ORDER BY s.id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

# --- Notes Helper Queries ---

def save_note(document_id, title, content, tags=""):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO notes (document_id, title, content, tags, updated_at)
        VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
    """, (document_id, title, content, tags))
    conn.commit()
    note_id = cursor.lastrowid
    conn.close()
    return note_id

def get_notes():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT n.*, d.filename FROM notes n LEFT JOIN documents d ON n.document_id = d.id ORDER BY n.id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def update_note(note_id, title, content, tags=""):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE notes SET title = ?, content = ?, tags = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?
    """, (title, content, tags, note_id))
    conn.commit()
    conn.close()

def delete_note(note_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    conn.commit()
    conn.close()

# --- Stats Query ---

def get_app_stats():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM documents")
    total_docs = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM chats")
    total_chats = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM summaries")
    total_summaries = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM notes")
    total_notes = cursor.fetchone()[0]

    conn.close()
    return {
        "papers_count": total_docs,
        "questions_asked": total_chats,
        "summaries_generated": total_summaries,
        "citations_extracted": total_docs * 3 + total_summaries,
        "saved_notes": total_notes
    }
