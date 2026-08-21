import os
import sqlite3
from datetime import datetime

DATABASE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'database')
DATABASE_PATH = os.path.join(DATABASE_DIR, 'agriculture.db')


def get_db_connection():
    """Establishes and returns a connection to the SQLite database."""
    os.makedirs(DATABASE_DIR, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initializes the database schema if tables do not exist."""
    os.makedirs(DATABASE_DIR, exist_ok=True)
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crop TEXT NOT NULL,
            image_path TEXT NOT NULL,
            prediction TEXT NOT NULL,
            confidence REAL NOT NULL,
            status TEXT NOT NULL,
            symptoms TEXT,
            guidance TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()


def insert_scan(crop, image_path, prediction, confidence, status, symptoms="", guidance=""):
    """Inserts a new scan result into the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO scans (crop, image_path, prediction, confidence, status, symptoms, guidance, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        crop,
        image_path,
        prediction,
        float(confidence),
        status,
        symptoms,
        guidance,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))
    scan_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return scan_id


def get_all_scans(limit=100):
    """Retrieves all scan records ordered by date descending."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM scans ORDER BY id DESC LIMIT ?', (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_scan_by_id(scan_id):
    """Retrieves a single scan record by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM scans WHERE id = ?', (scan_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def delete_scan(scan_id):
    """Deletes a scan record by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    # Get image path before deleting to clean up files
    cursor.execute('SELECT image_path FROM scans WHERE id = ?', (scan_id,))
    row = cursor.fetchone()
    image_path = row['image_path'] if row else None

    cursor.execute('DELETE FROM scans WHERE id = ?', (scan_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted, image_path


def get_dashboard_stats():
    """Calculates summary statistics for the farm health dashboard."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Total Scans
    cursor.execute('SELECT COUNT(*) as total FROM scans')
    total_scans = cursor.fetchone()['total']

    # Healthy vs Diseased vs Uncertain
    cursor.execute("SELECT COUNT(*) as count FROM scans WHERE status = 'healthy'")
    healthy_scans = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) as count FROM scans WHERE status = 'possible_disease'")
    diseased_scans = cursor.fetchone()['count']

    cursor.execute("SELECT COUNT(*) as count FROM scans WHERE status = 'uncertain'")
    uncertain_scans = cursor.fetchone()['count']

    # Most Scanned Crop
    cursor.execute('''
        SELECT crop, COUNT(*) as count 
        FROM scans 
        GROUP BY crop 
        ORDER BY count DESC 
        LIMIT 1
    ''')
    most_scanned_row = cursor.fetchone()
    most_scanned_crop = most_scanned_row['crop'] if most_scanned_row else "N/A"

    # Disease Distribution Breakdown
    cursor.execute('''
        SELECT prediction, COUNT(*) as count 
        FROM scans 
        GROUP BY prediction 
        ORDER BY count DESC
    ''')
    distribution_rows = cursor.fetchall()
    disease_distribution = {row['prediction']: row['count'] for row in distribution_rows}

    # Scan Activity Over Time (Last 14 days)
    cursor.execute('''
        SELECT substr(created_at, 1, 10) as scan_date, COUNT(*) as count
        FROM scans
        GROUP BY scan_date
        ORDER BY scan_date ASC
        LIMIT 14
    ''')
    activity_rows = cursor.fetchall()
    activity_dates = [row['scan_date'] for row in activity_rows]
    activity_counts = [row['count'] for row in activity_rows]

    # Recent scans (limit 10)
    cursor.execute('SELECT * FROM scans ORDER BY id DESC LIMIT 10')
    recent_scans = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return {
        'total_scans': total_scans,
        'healthy_scans': healthy_scans,
        'diseased_scans': diseased_scans,
        'uncertain_scans': uncertain_scans,
        'most_scanned_crop': most_scanned_crop,
        'disease_distribution': disease_distribution,
        'activity_dates': activity_dates,
        'activity_counts': activity_counts,
        'recent_scans': recent_scans
    }
