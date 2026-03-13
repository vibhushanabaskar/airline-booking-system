from db import get_connection

def initialize_database():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        username VARCHAR(50) PRIMARY KEY,
        password VARCHAR(50),
        role VARCHAR(10)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS flights (
        airline VARCHAR(50),
        class VARCHAR(50),
        seats INT,
        PRIMARY KEY (airline, class)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS passengers (
        ticket_number VARCHAR(20) PRIMARY KEY,
        username VARCHAR(50),
        passenger_name VARCHAR(50),
        age INT,
        gender VARCHAR(5),
        airline VARCHAR(50),
        class VARCHAR(50),
        from_city VARCHAR(50),
        to_city VARCHAR(50)
    )
    """)

    conn.commit()
    cur.close()
    conn.close()
