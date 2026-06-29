import os
import sqlite3
import re
import bcrypt

DB_PATH = "models/guardian_auth.db"

def init_db():
    """Initializes the SQLite database. Handles schema migrations on columns and tables."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 1. Check if 'users' table exists and needs migrations
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
    if cursor.fetchone():
        # Read column info to migrate database if needed
        cursor.execute("PRAGMA table_info(users)")
        columns = [row[1] for row in cursor.fetchall()]
        
        # Drop old schema with 'salt' if it still exists from ancient runs
        if 'salt' in columns:
            cursor.execute("DROP TABLE users")
            columns = []

    # 2. Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # 3. Add newer profile columns if they are missing
    cursor.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in cursor.fetchall()]
    
    if "name" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN name TEXT DEFAULT 'Security Agent'")
    if "email" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN email TEXT DEFAULT 'agent@guardianmail.ai'")
    if "last_login" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN last_login TIMESTAMP")
    if "profile_photo" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN profile_photo TEXT DEFAULT 'avatar_cyber.png'")
        
    # 4. Create activity_logs table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            action TEXT NOT NULL,
            details TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()

# Auto-initialize database on import
init_db()

def validate_password(password: str) -> tuple[bool, str]:
    """
    Validates password strength:
    - Minimum 8 characters.
    - At least one uppercase letter.
    - At least one lowercase letter.
    - At least one digit.
    - At least one special character.
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter."
    if not re.search(r'\d', password):
        return False, "Password must contain at least one digit."
    if not re.search(r'[!@#$%^&*(),.?":{}|<>\-_+=\[\]~`#;/\\%^]', password):
        return False, "Password must contain at least one special character (e.g. @, #, $, %, !)."
    
    return True, "Password is valid."

def register_user(username: str, password: str) -> tuple[bool, str]:
    """
    Registers a new user inside the SQLite database with bcrypt password hashing.
    Enforces password complexity checks and case-insensitive uniqueness checks.
    """
    username = username.strip()
    password = password.strip()
    
    if not username or not password:
        return False, "Username and password cannot be empty."
        
    is_valid, msg = validate_password(password)
    if not is_valid:
        return False, msg
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Check if username exists (using case-insensitive comparison supported by COLLATE NOCASE)
        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        if cursor.fetchone():
            conn.close()
            return False, f"Username '{username}' is already taken."
            
        # Hash password using bcrypt (bcrypt auto-generates secure unique salt internally)
        hashed_bytes = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        password_hash = hashed_bytes.decode('utf-8')
        
        # Insert user record
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash)
        )
        conn.commit()
        conn.close()
        
        # Log signup activity
        log_activity(username, "Signup", "User account registered successfully.")
        return True, "Registration successful! You can now log in."
        
    except sqlite3.IntegrityError as e:
        conn.close()
        err_msg = str(e)
        if "UNIQUE" in err_msg or "username" in err_msg:
            return False, f"Username '{username}' is already taken."
        return False, f"Database integrity error: {err_msg}"
    except Exception as e:
        if conn:
            conn.close()
        return False, f"Database error during registration: {str(e)}"

def authenticate_user(username: str, password: str) -> bool:
    """
    Authenticates a user against credentials stored in the SQLite database.
    """
    username = username.strip()
    password = password.strip()
    
    if not username or not password:
        return False
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return False
            
        stored_hash = row[0]
        # Verify using bcrypt.checkpw
        is_authenticated = bcrypt.checkpw(password.encode('utf-8'), stored_hash.encode('utf-8'))
        
        if is_authenticated:
            # Update last login timestamp and log activity
            update_last_login(username)
            log_activity(username, "Login", "User authenticated successfully.")
            
        return is_authenticated
        
    except Exception:
        if conn:
            conn.close()
        return False

def change_password(username: str, old_pass: str, new_pass: str) -> tuple[bool, str]:
    """
    Verifies the old password and updates the user's password to the new hash.
    Enforces full password validation rules.
    """
    username = username.strip()
    old_pass = old_pass.strip()
    new_pass = new_pass.strip()
    
    if not old_pass or not new_pass:
        return False, "Passwords cannot be empty."
        
    if not authenticate_user(username, old_pass):
        return False, "Current password is incorrect."
        
    is_valid, msg = validate_password(new_pass)
    if not is_valid:
        return False, msg
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        hashed_bytes = bcrypt.hashpw(new_pass.encode('utf-8'), bcrypt.gensalt())
        new_hash = hashed_bytes.decode('utf-8')
        
        cursor.execute("UPDATE users SET password_hash = ? WHERE username = ?", (new_hash, username))
        conn.commit()
        conn.close()
        
        log_activity(username, "Account Change", "Password updated successfully.")
        return True, "Password updated successfully!"
    except Exception as e:
        conn.close()
        return False, f"Failed to update password: {str(e)}"

def get_user_info(username: str) -> dict:
    """
    Fetches user account metadata (created_at, name, email, last_login, profile_photo) 
    from the SQLite database.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT created_at, name, email, last_login, profile_photo FROM users WHERE username = ?", 
            (username,)
        )
        row = cursor.fetchone()
        conn.close()
        if row:
            return {
                "username": username,
                "created_at": row[0],
                "name": row[1],
                "email": row[2],
                "last_login": row[3],
                "profile_photo": row[4]
            }
        return {}
    except Exception:
        if conn:
            conn.close()
        return {}

def update_profile_info(username: str, name: str, email: str) -> tuple[bool, str]:
    """
    Updates the profile information (Name and Email) inside the SQLite database.
    """
    username = username.strip()
    name = name.strip()
    email = email.strip()
    
    if not name or not email:
        return False, "Name and email columns cannot be empty."
        
    # Basic email format check
    if not re.match(r'[^@]+@[^@]+\.[^@]+', email):
        return False, "Please enter a valid email address."
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE users SET name = ?, email = ? WHERE username = ?", 
            (name, email, username)
        )
        conn.commit()
        conn.close()
        log_activity(username, "Account Change", f"Profile details updated: Name={name}, Email={email}")
        return True, "Profile details updated successfully!"
    except Exception as e:
        conn.close()
        return False, f"Database error updating profile: {str(e)}"

def update_last_login(username: str):
    """Updates the last_login timestamp column for the user."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE username = ?", 
            (username,)
        )
        conn.commit()
        conn.close()
    except Exception:
        if conn:
            conn.close()

def delete_user_account(username: str) -> tuple[bool, str]:
    """
    Deletes the user's account and logs, and purges all credentials.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        # Delete user
        cursor.execute("DELETE FROM users WHERE username = ?", (username,))
        # Purge logs
        cursor.execute("DELETE FROM activity_logs WHERE username = ?", (username,))
        conn.commit()
        conn.close()
        return True, "Account successfully deleted."
    except Exception as e:
        conn.close()
        return False, f"Failed to delete account: {str(e)}"

# ----------------- ACTIVITY LOGS IMPLEMENTATIONS -----------------

def log_activity(username: str, action: str, details: str):
    """
    Inserts a new operational activity record into the SQLite activity logs database.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO activity_logs (username, action, details) VALUES (?, ?, ?)",
            (username, action, details)
        )
        conn.commit()
        conn.close()
    except Exception:
        if conn:
            conn.close()

def get_activity_logs(username: str) -> list[dict]:
    """
    Loads all operational activity logs from the SQLite database.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT action, details, timestamp FROM activity_logs WHERE username = ? ORDER BY timestamp DESC LIMIT 100", 
            (username,)
        )
        rows = cursor.fetchall()
        conn.close()
        
        logs = []
        for r in rows:
            logs.append({
                "Action": r[0],
                "Details": r[1],
                "Timestamp": r[2]
            })
        return logs
    except Exception:
        if conn:
            conn.close()
        return []
