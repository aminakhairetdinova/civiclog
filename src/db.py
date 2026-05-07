import sqlite3
from pathlib import Path
import config

def init_db():
    db_path = config.get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            activity_type TEXT NOT NULL,
            organization TEXT,
            date TEXT NOT NULL,
            hours REAL NOT NULL,
            role TEXT,
            notes TEXT
        )
    ''')

    conn.commit()
    conn.close()

def get_all_activities():
    db_path = config.get_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM activities ORDER BY date DESC')
    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]

def add_activity(title, activity_type, organization, date, hours, role, notes):
    db_path = config.get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO activities (title, activity_type, organization, date, hours, role, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (title, activity_type, organization, date, hours, role, notes))

    conn.commit()
    conn.close()

def update_activity(activity_id, title, activity_type, organization, date, hours, role, notes):
    db_path = config.get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
        UPDATE activities
        SET title=?, activity_type=?, organization=?, date=?, hours=?, role=?, notes=?
        WHERE id=?
    ''', (title, activity_type, organization, date, hours, role, notes, activity_id))

    conn.commit()
    conn.close()

def delete_activity(activity_id):
    db_path = config.get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('DELETE FROM activities WHERE id=?', (activity_id,))
    conn.commit()
    conn.close()

def get_activity_by_id(activity_id):
    db_path = config.get_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM activities WHERE id=?', (activity_id,))
    row = cursor.fetchone()
    conn.close()

    return dict(row) if row else None
