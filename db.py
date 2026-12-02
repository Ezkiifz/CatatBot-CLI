import sqlite3
import bcrypt

db_name = "Catatbot.db"

def get_db_connect():
    db_catatbot = sqlite3.connect(db_name)
    db_catatbot.row_factory = sqlite3.Row
    return db_catatbot

def init_db():
    con = get_db_connect()
    cur = con.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fullname TEXT NOT NULL,
                    username TEXT NOT NULL,
                    email TEXT NOT NULL,
                    password BLOB NOT NULL, 
                    role TEXT NOT NULL DEFAULT 'user' CHECK (role IN ('admin', 'user')),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS activities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    activity_id INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (activity_id) REFERENCES activities (id)
                )''')
    con.commit()
    con.close()

def register_query(fullname, username, email, password):
    try:
        con = get_db_connect()
        cur = con.cursor()
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        cur.execute("INSERT INTO users (fullname, username, email, password, role) VALUES (?, ?, ?, ?, ?)", (fullname, username, email, hashed_password, "user"))
        con.commit()
        con.close()
        return True, "Registration Successfull"
    except Exception as exc:
        return False, f"Registration failed: {exc}"

def login_query(email, password):
    try:
        con = get_db_connect()
        cur = con.cursor()
        cur.execute("SELECT * FROM users WHERE email = ? AND role = ?", (email, "user"))
        user = cur.fetchone()
        con.close()
        if user and bcrypt.checkpw(password.encode('utf-8'), user['password']):
            return True, user
        else:
            return False, "Invalid email or password."
    except Exception as exc:
        return False, f"Login Failed: {exc}"

def login_admin_query(email, password):
    try:
        con = get_db_connect()
        cur = con.cursor()
        cur.execute("SELECT * FROM users WHERE email = ? AND role = ?", (email, "admin"))
        admin = cur.fetchone()
        con.close()

        if admin and bcrypt.checkpw(password.encode('utf-8'), admin['password']):
            return True, admin
        else:
            return False, "Invalid Admin Credentials"
    except Exception as exc:
        return False, f"Login Failed {exc}" 

def forgot_pass_query(new_password, email):
    try:
        con = get_db_connect()
        cur = con.cursor()
        user_forgot = cur.execute(
        "SELECT id FROM users WHERE email = ?",(email,)
        ).fetchone()
        if not user_forgot or not bcrypt.checkpw(new_password.encode('utf-8'), user_forgot['password']):
            return False, "User not found or password is incorrect."
        cur.execute(
            "UPDATE users SET password = ? WHERE email = ?",
            (new_password, email)
        )
        con.commit()
        con.close()
        return True, "Password updated successfully. Please log in again."
    except Exception as exc:
        return False, f"Update password failed, {exc}"
    
if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")

