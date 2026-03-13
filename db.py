import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": "localhost",
    "database": "airline_db",
    "user": "postgres",
    "password": os.getenv("DB_PASSWORD")
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

# ---------- AUTH ----------
def authenticate_user(username, password, role):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT 1 FROM users WHERE username=%s AND password=%s AND role=%s",
        (username, password, role)
    )
    ok = cur.fetchone() is not None
    cur.close()
    conn.close()
    return ok

def register_user(username, password):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO users (username, password, role)
        VALUES (%s,%s,'user')
        ON CONFLICT DO NOTHING
    """, (username, password))
    conn.commit()
    cur.close()
    conn.close()

# ---------- FLIGHTS ----------
def load_flights_from_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT airline, class, seats FROM flights")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    flights = {}
    for a, c, s in rows:
        flights.setdefault(a, {})[c] = s
    return flights

def save_flight_to_db(airline, cls, seats):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO flights VALUES (%s,%s,%s)
        ON CONFLICT (airline, class)
        DO UPDATE SET seats=EXCLUDED.seats
    """, (airline, cls, seats))
    conn.commit()
    cur.close()
    conn.close()

# ---------- PASSENGERS ----------
def load_passengers_from_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM passengers")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return list(rows)

def save_passenger_to_db(p):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO passengers
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, p)
    conn.commit()
    cur.close()
    conn.close()

def delete_passenger_from_db(ticket):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM passengers WHERE ticket_number=%s", (ticket,))
    conn.commit()
    cur.close()
    conn.close()

def update_passenger_details(ticket, name, age, gender, from_city, to_city):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE passengers
        SET passenger_name=%s, age=%s, gender=%s,
            from_city=%s, to_city=%s
        WHERE ticket_number=%s
    """, (name, age, gender, from_city, to_city, ticket))
    conn.commit()
    cur.close()
    conn.close()
