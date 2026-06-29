import sqlite3

def check():
    conn = sqlite3.connect("models/guardian_auth.db")
    c = conn.cursor()
    c.execute("SELECT name FROM sqlite_master WHERE type='table'")
    print("Tables:", c.fetchall())
    
    try:
        c.execute("SELECT * FROM users")
        print("Rows inside users:")
        for r in c.fetchall():
            print(r)
    except Exception as e:
        print("Error reading users table:", str(e))
        
    conn.close()

if __name__ == "__main__":
    check()
