from db import register_query, login_query, forgot_pass_query, login_admin_query
import sys
import msvcrt

def login():
    email    = input("\nInput your email address  : ").strip()
    password = input_password("Input your password       : ").strip()
    success_user, user_login = login_query(email, password)
    if success_user and user_login:
        print(f"\nWelcome {user_login['email']} to CatatBot App")
        homepage()
        return user_login

    success_admin, admin_login = login_admin_query(email, password)
    if success_admin and admin_login:
        print(f"\nWelcome {admin_login['email']} to Dashboard")
        dashboard()
        return admin_login
    
    print("\nEmail or password was wrong.")
    return None

MIN_PASSWORD = 10

def validasi_password(password):
    if len(password) < MIN_PASSWORD:
        return False, f"Password minimal {MIN_PASSWORD} karakter."
    return True, ""
def input_password(prompt="Input your password       : "):
    print(prompt, end="", flush=True)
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

def register():
    fullname = input("Input your name            : ").strip()
    username = input("Input your username        : ").strip()
    email    = input("Input your email address   : ").strip()

    while True:
        password = input_password("Input your password        : ").strip()
        ok, pesan = validasi_password(password)
        if ok:
            break
        print(pesan)

    success, message = register_query(fullname, username, email, password)
    print(message)
    if success:
        print(f"Selamat datang, {fullname}!")

def logout():
    print("\nLogout succesfull. Return to main menu....\n")
    return None
    
def forgot_password():
    email        = input("Input your email address  : ").strip()
    new_password = getpass("Input new password      : ").strip()
    success, msg = forgot_pass_query(new_password, email)
    print(msg)
    if success:
        login()

def chatbot_feat():
    # Chatbot feature logic here
    # Coming soon
    pass

def homepage():
    while True:
        print("\n================================")
        print("      Welcome to CatatBot CLI!    ")
        print("================================")
        print("1. Profile         ")
        print("2. CatatBot Feature")
        print("3. Activities Data")
        print("4. Logout")
        choice_list = int(input("Input (1/2/3): "))
        if choice_list == 1:
            profile()
        elif choice_list == 2:
            chatbot_feat()
        elif choice_list == 3:
            activities_user_data_page_user()
        elif choice_list == 4:
            logout()
            break
        else:
            print("\nYou have entered the number incorrectly.")
            retry = str(input("Try Again? (y/n): ")).strip().lower()
            if retry == "y" and retry == "yes":
                continue

def dashboard():
    while True:
        print("\n================================")
        print("            DASHBOARD           ")
        print("================================")
        print("1. User Data")
        print("2. Activities User Data")
        print("3. Logout")
        choice_list = int(input("Input (1/2/3): "))
        if choice_list == 1:
            user_data_page()
        elif choice_list == 2:
            activities_user_data_page_admin()
        elif choice_list == 3:
            logout()
            break
        else:
            print("\nYou have entered the number incorrectly.")
            retry = str(input("Try Again? (y/n): ")).strip().lower()
            if retry == "y" and retry == "yes":
                continue

def profile():
    pass

def user_data_page():
    pass

def activities_user_data_page_admin():
    pass

def activities_user_data_page_user():
    pass

if __name__ == "__main__":
    while True:
        print("\n================================")
        print("    Welcome to CatatBot CLI!    ")
        print("================================")
        print("1. Login   ")
        print("2. Register")
        print("3. Exit    ")
        choice_list = int(input("Input (1/2/3): ")) 
        if choice_list == 1:
            login()
        elif choice_list == 2:
            register()
        elif choice_list == 3:
            sys.exit()        
        else:
            print("\nYou have entered the number incorrectly.")
            retry = str(input("Try Again? (y/n): ")).strip().lower()
            if retry == "y" and retry == "yes":
                continue
            else:
                sys.exit()

