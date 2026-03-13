import psycopg2

def create_database():
    conn = psycopg2.connect(
        host="localhost",
        database="postgres",
        user="postgres",
        password="Vibhu@2004"  # CHANGE
    )
    conn.autocommit = True
    cur = conn.cursor()

    cur.execute("SELECT 1 FROM pg_database WHERE datname='airline_db'")
    if not cur.fetchone():
        cur.execute("CREATE DATABASE airline_db")
        print("Database airline_db created.")
    else:
        print("Database airline_db already exists.")

    cur.close()
    conn.close()

if __name__ == "__main__":
    create_database()
