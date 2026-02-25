import sqlite3
import json
from datetime import datetime

DB_NAME = "finance_analyzer.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS analysis_jobs (
            id TEXT PRIMARY KEY,
            user_id TEXT,
            filename TEXT,
            query TEXT,
            result TEXT,
            status TEXT,
            created_at TIMESTAMP,
            updated_at TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def create_job(job_id, user_id, filename, query):
    conn = get_db_connection()
    now = datetime.now()
    conn.execute('''
        INSERT INTO analysis_jobs (id, user_id, filename, query, status, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (job_id, user_id, filename, query, 'queued', now, now))
    conn.commit()
    conn.close()

def update_job_result(job_id, result_data, status='finished'):
    conn = get_db_connection()
    now = datetime.now()
    result_str = json.dumps(result_data) if isinstance(result_data, (dict, list)) else str(result_data)
    conn.execute('''
        UPDATE analysis_jobs SET result = ?, status = ?, updated_at = ? WHERE id = ?
    ''', (result_str, status, now, job_id))
    conn.commit()
    conn.close()

def get_job(job_id):
    conn = get_db_connection()
    job = conn.execute('SELECT * FROM analysis_jobs WHERE id = ?', (job_id,)).fetchone()
    conn.close()
    if job:
        job_dict = dict(job)
        if job_dict['result']:
            try:
                job_dict['result'] = json.loads(job_dict['result'])
            except json.JSONDecodeError:
                pass
        return job_dict
    return None

def get_recent_jobs(limit=10):
    conn = get_db_connection()
    jobs = conn.execute('SELECT id, user_id, filename, status, created_at FROM analysis_jobs ORDER BY created_at DESC LIMIT ?', (limit,)).fetchall()
    conn.close()
    return [dict(job) for job in jobs]


init_db()
