import msvcrt
from ui import (
    clear_screen, header, ask, show_success, show_error, show_info, pause
)
from db import (
    login_query, login_admin_query, register_query
)
from user_pages import homepage
from admin_pages import dashboard
MIN_PASSWORD = 10

def password_validation(password):

    if len(password) < MIN_PASSWORD:
        return False, f"Password must be at least {MIN_PASSWORD} characters long."
    return True, ""

def input_password(input_pass="Input your password       : "):
    print(input_pass, end="", flush=True)
    password = ""
    while True:
        ch = msvcrt.getch()
        if ch in (b"\r", b"\n"):
            print()
            break
        elif ch == b"\x08":
            if len(password) > 0:
                password = password[:-1]
                print("\b \b", end="", flush=True)
        else:
            password += ch.decode("utf-8", errors="ignore")
            print("*", end="", flush=True)
    return password.strip()

def login():
    clear_screen()
    header("Welcome Back!", "Login for continue your journey with CatatBot")
    print()
    username = ask("Username").strip()
    password = input_password(f"{'Password'.ljust(18)}: ").strip()

    if not username and not password:
        show_error("Username and password cannot be empty.")
        return None
    elif not username or not password:
        show_error("Username or password cannot be empty.")
        return None

    success_user, user_login = login_query(username, password)
    if success_user and user_login:
        show_success(f"Welcome, {user_login['fullname']}!")
        pause("Press Enter to enter CatatBot...")
        homepage(user_login)
        return user_login

    success_admin, admin_login = login_admin_query(username, password)
    if success_admin and admin_login:
        show_success(f"Welcome, {admin_login['fullname']}! (Admin)")
        pause("Press Enter to enter Dashboard...")
        dashboard(admin_login)
        return admin_login

    show_error("Username or password is incorrect.")
    return None

def register():
    clear_screen()
    header("Create Account", "Register and start recording your activities with CatatBot")
    print()
    fullname = ask("Full Name")
    username = ask("Username")
    email = ask("Email")

    if not fullname and not username and not email:
        show_error("Registration failed. All fields cannot be empty.")
        return
    elif not fullname or not username or not email:
        show_error("Registration failed. Please fill in all required fields.")
        return

    if " " in username:
            show_error("Registration failed. Username cannot contain spaces.")
            return

    if not email.lower().endswith(("@gmail.com", "@yahoo.com", "@outlook.com")):
        show_error("Registration failed. Email must end with @gmail.com, @yahoo.com, or @outlook.com.")
        return

    while True:
        show_info(f"(Minimum password is {MIN_PASSWORD} character)")
        password = input_password(f"{'Password'.ljust(18)}: ").strip()
        ok, msg = password_validation(password)
        if not ok:
            show_error(msg)
            continue
        confirm_pw = input_password(f"{'Confirm Password'.ljust(18)}: ").strip()
        if confirm_pw != password:
            show_error("Passwords do not match. Please try again.")
            continue
        break

    success, message = register_query(fullname, username, email, password)
    if success:
        show_success(f"{message}. Welcome, {fullname}!")
        show_info("Please select Login to enter.")
    else:
        show_error(message)

def logout():
    show_success("Logout successful. Returning to main menu...")
    return None