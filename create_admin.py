from db import get_connection

def create_admin():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO users VALUES ('admin','admin123','admin')
        ON CONFLICT DO NOTHING
    """)
    conn.commit()
    cur.close()
    conn.close()

if __name__ == "__main__":
    create_admin()
