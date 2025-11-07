import sqlite3
from pathlib import Path

DB_PATH = Path("plates.db")

SAMPLE_DATA = [
    ("WJ59FHA", "Sanskruti Gosavi", 2018, "SUV", "1000"),
    ("HPO1H5011", "Geetanjali Bankar", 2020, "Demo vehicle", "2000"),

]

def normalize_plate(s: str) -> str:
    if not s:
        return s
    return ''.join(ch for ch in s.upper() if ch.isalnum())

def init_db(path=DB_PATH):
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS owners (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plate TEXT UNIQUE,
        owner_name TEXT,
        year_of_registration INTEGER,
        notes TEXT,
        totalfine INTEGER
    )
    """)
    conn.commit()
    conn.close()

def add_sample_data(path=DB_PATH):
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    # Corrected order — notes first, then totalfine
    for plate, owner, year, notes, totalfine in SAMPLE_DATA:
        plate_norm = normalize_plate(plate)
        cur.execute(
            "INSERT OR IGNORE INTO owners (plate, owner_name, year_of_registration, notes, totalfine) VALUES (?, ?, ?, ?, ?)",
            (plate_norm, owner, year, notes, totalfine)
        )
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    add_sample_data()
    print(f"Database initialized at {DB_PATH.resolve()} with sample entries.")
