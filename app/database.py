"""SQLite mock restaurant inventory and reservation persistence."""
import sqlite3
from pathlib import Path
from datetime import date, timedelta

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "restaurant.db"

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("""
      CREATE TABLE IF NOT EXISTS restaurant_tables(
        table_id TEXT PRIMARY KEY, capacity INTEGER NOT NULL,
        seating_type TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1
      )
    """)
    conn.execute("""
      CREATE TABLE IF NOT EXISTS reservations(
        reservation_id TEXT PRIMARY KEY, table_id TEXT NOT NULL,
        customer_name TEXT, party_size INTEGER NOT NULL, booking_date TEXT NOT NULL,
        booking_time TEXT NOT NULL, seating_preference TEXT NOT NULL,
        status TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(table_id) REFERENCES restaurant_tables(table_id)
      )
    """)
    conn.commit()
    return conn

def initialize_database(reset_demo=False):
    conn = get_connection()
    if reset_demo:
        conn.execute("DELETE FROM reservations")
        conn.execute("DELETE FROM restaurant_tables")
    count = conn.execute("SELECT COUNT(*) FROM restaurant_tables").fetchone()[0]
    if count == 0:
        tables = [
            ("T01",2,"indoor"),("T02",2,"window"),("T03",4,"indoor"),
            ("T04",4,"window"),("T05",4,"outdoor"),("T06",6,"indoor"),
            ("T07",6,"outdoor"),("T08",8,"indoor"),("T09",8,"window"),
            ("T10",10,"outdoor")
        ]
        conn.executemany("INSERT INTO restaurant_tables(table_id,capacity,seating_type) VALUES(?,?,?)", tables)
    if reset_demo:
        # A known occupied slot makes the "offer alternatives" use case reproducible.
        d = date.today().isoformat()
        conn.execute("""INSERT INTO reservations
          (reservation_id,table_id,customer_name,party_size,booking_date,booking_time,seating_preference,status)
          VALUES('DEMO-LOCK-1','T04','Demo seed',4,?,?, 'window','CONFIRMED')""", (d,"19:00"))
        conn.execute("""INSERT INTO reservations
          (reservation_id,table_id,customer_name,party_size,booking_date,booking_time,seating_preference,status)
          VALUES('DEMO-LOCK-2','T09','Demo seed',4,?,?, 'window','CONFIRMED')""", (d,"19:00"))
    conn.commit()
    conn.close()

def find_available_tables(party_size, booking_date, booking_time, seating_preference,
                          exclude_reservation_id=None):
    conn = get_connection()
    rows = conn.execute("""
      SELECT t.table_id,t.capacity,t.seating_type
      FROM restaurant_tables t
      WHERE t.active=1 AND t.capacity>=?
        AND (?='any' OR t.seating_type=?)
        AND NOT EXISTS (
          SELECT 1 FROM reservations r
          WHERE r.table_id=t.table_id AND r.booking_date=? AND r.booking_time=?
            AND r.status='CONFIRMED'
            AND (? IS NULL OR r.reservation_id<>?)
        )
      ORDER BY t.capacity ASC
    """, (party_size,seating_preference,seating_preference,booking_date,booking_time,
          exclude_reservation_id,exclude_reservation_id)).fetchall()
    conn.close()
    return [dict(x) for x in rows]

def create_reservation(details, table_id):
    conn = get_connection()
    conn.execute("""
      INSERT INTO reservations(reservation_id,table_id,customer_name,party_size,booking_date,
        booking_time,seating_preference,status)
      VALUES(?,?,?,?,?,?,?,'CONFIRMED')
    """, (details["reservation_id"],table_id,details.get("customer_name","Guest"),
          details["party_size"],details["booking_date"],details["booking_time"],
          details["seating_preference"]))
    conn.commit()
    conn.close()

def get_reservation(reservation_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM reservations WHERE reservation_id=?", (reservation_id,)).fetchone()
    conn.close()
    return dict(row) if row else None

def cancel_reservation(reservation_id):
    conn = get_connection()
    cur = conn.execute("UPDATE reservations SET status='CANCELLED' WHERE reservation_id=? AND status='CONFIRMED'",
                       (reservation_id,))
    conn.commit()
    changed = cur.rowcount
    conn.close()
    return changed == 1

def update_reservation(reservation_id, details, table_id):
    """Update an existing confirmed reservation while retaining its ID."""
    conn = get_connection()
    cur = conn.execute("""
      UPDATE reservations
      SET table_id=?, customer_name=?, party_size=?, booking_date=?, booking_time=?,
          seating_preference=?
      WHERE reservation_id=? AND status='CONFIRMED'
    """, (table_id, details["customer_name"], details["party_size"],
          details["booking_date"], details["booking_time"],
          details["seating_preference"], reservation_id))
    conn.commit()
    changed = cur.rowcount
    conn.close()
    return changed == 1

def list_reservations():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM reservations ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(x) for x in rows]
