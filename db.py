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
                    status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'inactive')),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS activities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    description TEXT,
                    duration TEXT,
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
        cur.execute("INSERT INTO users (fullname, username, email, password, role, status) VALUES (?, ?, ?, ?, ?, ?)", (fullname, username, email, hashed_password, "user", "active"))
        con.commit()
        con.close()
        return True, "Registration Successfull"
    except Exception as exc:
        return False, f"Registration failed: {exc}"

def login_query(email, password):
    try:
        con = get_db_connect()
        cur = con.cursor()
        cur.execute(
            "SELECT * FROM users WHERE email = ? AND role = ? AND status = ?",
            (email, "user", "active")
        )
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
        cur.execute(
        "SELECT * FROM users WHERE email = ? AND role = ? AND status = ?",
        (email, "admin", "active")
  )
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

def get_user_by_id(user_id):
    try:
        con = get_db_connect()
        cur = con.cursor()
        cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user = cur.fetchone()
        con.close()
        if user:
            return True, user
        return False, "User not found."
    except Exception as exc:
        return False, f"Get profile failed: {exc}"

def update_profile_query(user_id, fullname, username, email):
    try:
        con = get_db_connect()
        cur = con.cursor()
        cur.execute("SELECT id FROM users WHERE email = ? AND id != ?", (email, user_id))
        if cur.fetchone():
            con.close()
            return False, "Email is already used by another account."
        cur.execute(
            "UPDATE users SET fullname = ?, username = ?, email = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (fullname, username, email, user_id)
        )
        con.commit()
        con.close()
        return True, "Profile updated successfully."
    except Exception as exc:
        return False, f"Update profile failed: {exc}"    

def change_password_query(user_id, old_password, new_password):
    try:
        con = get_db_connect()
        cur = con.cursor()
        cur.execute("SELECT password FROM users WHERE id = ?", (user_id,))
        row = cur.fetchone()
        if not row or not bcrypt.checkpw(old_password.encode('utf-8'), row['password']):
            con.close()
            return False, "Old password is incorrect."
        hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
        cur.execute(
            "UPDATE users SET password = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (hashed_password, user_id)
        )
        con.commit()
        con.close()
        return True, "Password changed successfully."
    except Exception as exc:
        return False, f"Change password failed: {exc}"

def chat_activity_query(user_id, description, duration):
    try:
        con = get_db_connect()
        cur = con.cursor()
        cur.execute("INSERT INTO activities (user_id, description, duration) VALUES (?, ?, ?)", (user_id, description, duration))
        activity_id = cur.lastrowid
        con.commit()
        con.close()
        return True, activity_id
    except Exception as exc:
        return False, f"Chat activity logging failed: {exc}"

def log_chat_history(activity_id):
    try:
        con = get_db_connect()
        cur = con.cursor()
        cur.execute("INSERT INTO chat_history (activity_id) VALUES (?)", (activity_id,))
        con.commit()
        con.close()
        return True, "Chat history logged successfully."
    except Exception as exc:
        return False, f"Log chat history failed: {exc}"

def get_chat_history(activity_id):
    try:
        con = get_db_connect()
        cur = con.cursor()
        cur.execute("SELECT * FROM chat_history WHERE activity_id = ? ORDER BY created_at DESC", (activity_id,))
        history = cur.fetchall()
        con.close()
        return True, history
    except Exception as exc:
        return False, f"Get chat history failed: {exc}"

def get_user_activities(user_id):
    try:
        con = get_db_connect()
        cur = con.cursor()
        cur.execute("SELECT * FROM activities WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
        activities = cur.fetchall()
        con.close()
        return True, activities
    except Exception as exc:
        return False, f"Get user activities failed: {exc}"

def get_activity_by_id(activity_id):
    try:
        con = get_db_connect()
        cur = con.cursor()
        cur.execute("SELECT * FROM activities WHERE id = ?", (activity_id,))
        activity = cur.fetchone()
        con.close()
        if activity:
            return True, activity
        return False, "Activity not found."
    except Exception as exc:
        return False, f"Get activity failed: {exc}"


# Admin - Manage User Functions

def get_all_users_query():
    try:
        con = get_db_connect()
        cur = con.cursor()

        cur.execute("""
            SELECT 
                users.id,
                users.fullname,
                users.username,
                users.email,
                users.role,
                users.status,
                users.created_at,
                COUNT(activities.id) AS total_activities
            FROM users
            LEFT JOIN activities ON users.id = activities.user_id
            GROUP BY users.id
            ORDER BY users.id ASC
        """)

        users = cur.fetchall()
        con.close()
        return True, users

    except Exception as exc:
        return False, f"Failed to retrieve users: {exc}"


def get_user_detail_query(user_id):
    try:
        con = get_db_connect()
        cur = con.cursor()

        cur.execute("""
            SELECT
                users.id,
                users.fullname,
                users.username,
                users.email,
                users.role,
                users.status,
                users.created_at,
                users.updated_at,
                COUNT(activities.id) AS total_activities
            FROM users
            LEFT JOIN activities ON users.id = activities.user_id
            WHERE users.id = ?
            GROUP BY users.id
        """, (user_id,))

        user = cur.fetchone()
        con.close()

        if user:
            return True, user

        return False, "User not found."

    except Exception as exc:
        return False, f"Failed to retrieve user detail: {exc}"


def update_user_admin_query(user_id, fullname, username, email, role, status):
    try:
        con = get_db_connect()
        cur = con.cursor()

        # Check email duplication
        cur.execute(
            "SELECT id FROM users WHERE email = ? AND id != ?",
            (email, user_id)
        )

        if cur.fetchone():
            con.close()
            return False, "Email is already used by another account."

        cur.execute("""
            UPDATE users
            SET fullname = ?,
                username = ?,
                email = ?,
                role = ?,
                status = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (fullname, username, email, role, status, user_id))

        if cur.rowcount == 0:
            con.close()
            return False, "User not found."

        con.commit()
        con.close()

        return True, "User updated successfully."

    except Exception as exc:
        return False, f"Update user failed: {exc}"


def delete_user_admin_query(user_id):
    try:
        con = get_db_connect()
        cur = con.cursor()

        # Get all activity IDs belonging to this user
        cur.execute(
            "SELECT id FROM activities WHERE user_id = ?",
            (user_id,)
        )

        activities = cur.fetchall()

        # Delete related chat history first
        for activity in activities:
            cur.execute(
                "DELETE FROM chat_history WHERE activity_id = ?",
                (activity['id'],)
            )

        # Delete activities
        cur.execute(
            "DELETE FROM activities WHERE user_id = ?",
            (user_id,)
        )

        # Delete user
        cur.execute(
            "DELETE FROM users WHERE id = ?",
            (user_id,)
        )

        if cur.rowcount == 0:
            con.rollback()
            con.close()
            return False, "User not found."

        con.commit()
        con.close()

        return True, "User deleted successfully."

    except Exception as exc:
        con.rollback()
        con.close()
        return False, f"Delete user failed: {exc}"


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")

def get_all_users():
    try:
        con = get_db_connect()
        cur = con.cursor()
        cur.execute("SELECT id, fullname, username, email, status FROM users WHERE role = ?", ("user",))
        users = cur.fetchall()
        con.close()
        return True, users
    except Exception as exc:
        return False, f"Get users failed: {exc}"

def get_all_activities():
    try:
        con = get_db_connect()
        cur = con.cursor()
        cur.execute("SELECT user_id FROM activities")
        rows = cur.fetchall()
        con.close()
        return True, rows
    except Exception as exc:
        return False, f"Get activities failed: {exc}"

