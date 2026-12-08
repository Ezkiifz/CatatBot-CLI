from db import get_activity_by_id, register_query, login_query, forgot_pass_query, login_admin_query, get_user_by_id, update_profile_query, change_password_query, chat_activity_query, get_user_activities, log_chat_history, get_all_activities, get_all_users
from db import get_activity_by_id, register_query, login_query, forgot_pass_query, login_admin_query, get_user_by_id, update_profile_query, change_password_query, chat_activity_query, get_user_activities, log_chat_history,  get_all_users_query, get_user_detail_query, update_user_admin_query, delete_user_admin_query
import msvcrt
import os 
import requests
from dotenv import load_dotenv
load_dotenv()

# User and Admin Authentication Functions
def homepage(user):
    while True:
        print("\n================================")
        print("      Welcome to CatatBot CLI!    ")
        print("================================")
        print("1. Profile         ")
        print("2. CatatBot Feature")
        print("3. History of Activities")
        print("4. Rankings")
        print("5. Logout")
        choice_list = int(input("Input (1/2/3/4/5): ").strip())
        if choice_list == 1:
            user_profile(user)
        elif choice_list == 2:
            chatbot_feat(user)
        elif choice_list == 3:
            history_activities(user)
        elif choice_list == 4:
            rankings()
        elif choice_list == 5:
            logout()
            break
        else:
            print("\nYou have entered the number incorrectly.")
            retry = str(input("Try Again? (y/n): ")).strip().lower()
            if retry == "y" or retry == "yes":
                continue

def user_profile(user):
    '''Manage user profile, allowing them to view and edit their information.'''
    user_id = user['id']
    while True:
        ok, current = get_user_by_id(user_id)
        if ok:
            user = current
            print("\n================================")
            print("           USER PROFILE          ")
            print("==================================")
            print(f"Fullname : {user['fullname']}")
            print(f"Username : {user['username']}")
            print(f"Email    : {user['email']}")
            print("--------------------------------")
            print("1. Edit Profile")
            print("2. Change Password")
            print("3. Back to Homepage")
            choice_list1 = int(input("Input (1/2/3): ").strip())
            if choice_list1 == 1:
                user = edit_profile(user)
            elif choice_list1 == 2:
                user = change_password(user)
            elif choice_list1 == 3:
                return user
            else:
                print("\nYou have entered the number incorrectly.")
                retry = str(input("Try Again? (y/n): ")).strip().lower()
                if retry == "y" and retry == "yes":
                    continue
        else:
            print(f"\n{current}")
            return user

def chatbot_feat(user):
    API = os.getenv("API_KEY")
    model = "gemini-flash-lite-latest"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    if not API:
        print("API key is not set. Please set the API_KEY environment variable.")
        return
    while True:
        print("[CatatBot AI] : Please give me report about what would you like to do today and tomorrow")
        user_input = input("[You]         : ").strip()
        duration_input = input("[CatatBot]    : How long did you spend on this activity? (e.g., 1 hour 30 minutes): ").strip()
        obj =  {
            "contents":[{
                "parts": [{
                    "text": (
                        f"Reply strictly in this exact format without any extra text: "
                        f"\n'Summarize : <short summary in second person ('you')> and i will record your report'. "
                        f"User report: {user_input} and duration: {duration_input}"
                    )
                }]
            }]
        }
        res = requests.post(
            url,
            headers={'Content-Type': 'application/json', 'x-goog-api-key': API},
            json=obj
        )
        if res.status_code == 200:
            response_data = res.json()
            if 'candidates' in response_data and len(response_data['candidates']) > 0:
                answer = response_data['candidates'][0]['content']['parts'][0]['text']
                print(f"\nCatatBot: {answer}")
                history_success, history_msg = chat_activity_query(user['id'], user_input, duration_input)
                if not history_success:
                    print(f"\nFailed to log chat activity: {history_msg}")
                else:
                    log_chat_history(history_msg)
            else:
                print("\nCatatBot: Sorry, I couldn't generate a response. Please try again.")
                try_again = str(input("Try Again? (y/n): ")).strip().lower()
                if try_again == "y" or try_again == "yes":
                    continue
            input_again = str(input("\nDo you want to ask again? (y/n): ")).strip().lower()
            if input_again == "y" or input_again == "yes":
                continue
            else:
                break
        elif res.status_code == 429:
            print("\nCatatBot: API rate limit reached. Please wait a moment and try again.")
            break
        else:
            print(f"\nCatatBot: Failed to get response from API. Status code: {res.status_code}")
            print(res.text)

def logout():
    print("\nLogout succesfull. Return to main menu....\n")
    return None
    
def forgot_password():
    email        = input("Input your email address  : ").strip()
    new_password = input_password("Input new password      : ").strip()
    success, msg = forgot_pass_query(new_password, email)
    print(msg)
    if success:
        login()

def login():
    email    = input("\nInput your email address  : ").strip()
    password = input_password("Input your password       : ").strip()
    success_user, user_login = login_query(email, password)
    if success_user and user_login:
        print(f"\nWelcome {user_login['email']} to CatatBot App")
        homepage(user_login)
        return user_login

    success_admin, admin_login = login_admin_query(email, password)
    if success_admin and admin_login:
        print(f"\nWelcome {admin_login['email']} to Dashboard")
        dashboard(admin_login)
        return admin_login
    
    print("\nEmail or password was wrong.")
    return None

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

def register():
    fullname = input("Input your name            : ").strip()
    username = input("Input your username        : ").strip()
    email    = input("Input your email address   : ").strip()

    while True:
        password = input_password("Input your password        : ").strip()
        ok, msg = password_validation(password)
        if ok:
            break
        print(msg)

    success, message = register_query(fullname, username, email, password)
    print(message)
    if success:
        print(f"Welcome, {fullname}!")

def history_activities(user):
    while True:
        user_id = user['id']
        ok, activities = get_user_activities(user_id)
        if not ok:
            print(f"\nFailed to retrieve activities: {activities}")
            return
        print("\n=====================================================================================")
        print("============================== History Activities =================================")
        print("=====================================================================================")
        print("No. | Description | Duration | Time Recorded | Action")
        print("-------------------------------------------------------------------------------------")
        for i, activity in enumerate(activities, start=1):
            print(f"{i}.  | {activity['description']} | {activity['duration']} | {activity['created_at']} | [Detail]")
        print("=====================================================================================")
        input_detail = input("\nDo you want to see the detail of an activity? (y/n): ").strip().lower()
        if input_detail == "y" or input_detail == "yes":
            activity_number = int(input("Enter the activity number: ").strip())
            if 1 <= activity_number <= len(activities):
                selected_activity = activities[activity_number - 1]
                detail_activity(selected_activity['id'])
            else:
                print("Invalid activity number.")
                input_again = str(input("Try Again? (y/n): ")).strip().lower()
                if input_again == "y" or input_again == "yes":
                    continue
                else:
                    break
        else:
            break
            
def detail_activity(activity_id):
    while True:
        ok, activity = get_activity_by_id(activity_id)
        if not ok:
            print(f"\nFailed to retrieve activity details: {activity}")
            return
        print("\n============================== Activity Detail =================================")
        print("=====================================================================================")
        print(f"Description : {activity['description']}")
        print(f"Duration    : {activity['duration']}")
        print(f"Time Recorded: {activity['created_at']}")
        print("=====================================================================================")
        back = str(input("\nBack to History Activities? (y/n): ")).strip().lower()
        if back == "y" or back == "yes":
            break

def rankings():
    ok_u, users = get_all_users()
    ok_a, activities = get_all_activities()
    if not ok_u or not ok_a:
        print("\nFailed to load ranking data.")
        return

    count = {}   
    names = {}   
    for u in users:
        count[u['id']] = 0
        names[u['id']] = u['username']

    for a in activities:
        if a['user_id'] in count:
            count[a['user_id']] += 10

    urutan = sorted(count, key=count.get, reverse=True)

    print("\n================ RANKINGS ================")
    print("Rank | Username | Total Points")
    for i, uid in enumerate(urutan, start=1):
        print(f"{i}. | {names[uid]} | {count[uid]} XP")
    input("\nPress Enter to go back...")

# Admin dashboard and profile management functions
def dashboard(admin):
    while True:
        print("\n================================")
        print("            DASHBOARD           ")
        print("================================")
        print("1. Manage User Data")
        print("2. Profile")
        print("3. Logout")
        choice_list = int(input("Input (1/2/3): ").strip())
        if choice_list == 1:
            manage_user_data_page(admin['id'])
        elif choice_list == 2:
            admin = admin_profile(admin)
        elif choice_list == 3:
            logout()
            break
        else:
            print("\nYou have entered the number incorrectly.")
            retry = str(input("Try Again? (y/n): ")).strip().lower()
            if retry == "y" and retry == "yes":
                continue

def admin_profile(admin):
    '''Manage admin profile, allowing them to view and edit their information.'''
    admin_id = admin['id']
    while True:
        ok, current = get_user_by_id(admin_id)
        if ok:
            admin = current
            print("\n================================")
            print("           ADMIN PROFILE          ")
            print("==================================")
            print(f"Fullname : {admin['fullname']}")
            print(f"Username : {admin['username']}")
            print(f"Email    : {admin['email']}")
            print("--------------------------------")
            print("1. Edit Profile")
            print("2. Change Password")
            print("3. Back to Dashboard")
            choice_list1 = int(input("Input (1/2/3): ").strip())
            if choice_list1 == 1:
                admin = edit_profile(admin)
            elif choice_list1 == 2:
                admin = change_password(admin)
            elif choice_list1 == 3:
                return admin
            else:
                print("\nYou have entered the number incorrectly.")
                retry = str(input("Try Again? (y/n): ")).strip().lower()
                if retry == "y" and retry == "yes":
                    continue
        else:
            print(f"\n{current}")
            return admin

def edit_profile(admin):
    print("\n(Leave blank if you don't want to change the profile)")
    fullname = input(f"New name : ").strip()
    username = input(f"New username : ").strip()
    email    = input(f"New email : ").strip()
    success, msg = update_profile_query(admin['id'], fullname, username, email)
    print(f"\n{msg}")

    if success:
        ok, updated_admin = get_user_by_id(admin['id'])
        if ok:
            return updated_admin
    return admin

def change_password(admin):
    old_password = input_password("Input your old password : ").strip()
    new_password = input_password("Input your new password : ").strip()
    success, message = change_password_query(admin['id'], old_password, new_password)
    print(f"\n{message}")

    if success:
        ok, updated_admin = get_user_by_id(admin['id'])
        if ok:
            return updated_admin
    return admin


def manage_user_data_page(admin_id=None):
    while True:
        success, users = get_all_users_query()

        if not success:
            print(f"\n{users}")
            return

        print("\n==============================================")
        print("                MANAGE USER                  ")
        print("==============================================")
        print("ID | Fullname | Username | Role | Status | Activity")
        print("----------------------------------------------")

        for user in users:
            print(
                f"{user['id']} | "
                f"{user['fullname']} | "
                f"{user['username']} | "
                f"{user['role']} | "
                f"{user['status']} | "
                f"{user['total_activities']}"
            )

        print("----------------------------------------------")
        print("1. View User Detail")
        print("2. Edit User")
        print("3. Delete User")
        print("4. Back to Dashboard")

        choice = input("\nChoose menu (1-4): ").strip()

        if choice == "1":
            try:
                user_id = int(input("Enter User ID: "))
                view_user_detail(user_id)
            except ValueError:
                print("Invalid User ID.")

        elif choice == "2":
            try:
                user_id = int(input("Enter User ID: "))
                edit_user_data(user_id)
            except ValueError:
                print("Invalid User ID.")

        elif choice == "3":
            try:
                user_id = int(input("Enter User ID: "))

                if admin_id is not None and user_id == admin_id:
                    print("You cannot delete your own admin account.")
                    continue

                delete_user_data(user_id)

            except ValueError:
                print("Invalid User ID.")

        elif choice == "4":
            return

        else:
            print("Invalid menu choice.")


def view_user_detail(user_id):
    success, user = get_user_detail_query(user_id)

    if not success:
        print(f"\n{user}")
        return

    print("\n================================")
    print("           USER DETAIL          ")
    print("================================")
    print(f"ID User       : {user['id']}")
    print(f"Fullname      : {user['fullname']}")
    print(f"Username      : {user['username']}")
    print(f"Email         : {user['email']}")
    print(f"Role          : {user['role']}")
    print(f"Account Status: {user['status']}")
    print(f"Total Activity: {user['total_activities']}")
    print(f"Created At    : {user['created_at']}")
    print(f"Updated At    : {user['updated_at']}")
    print("================================")

    input("\nPress Enter to continue...")


def edit_user_data(user_id):
    success, user = get_user_detail_query(user_id)

    if not success:
        print(f"\n{user}")
        return

    print("\n================================")
    print("             EDIT USER          ")
    print("================================")
    print(f"ID User  : {user['id']} (Cannot be changed)")

    print("\nLeave blank to keep the current value.")

    fullname = input(
        f"Fullname [{user['fullname']}]: "
    ).strip() or user['fullname']

    username = input(
        f"Username [{user['username']}]: "
    ).strip() or user['username']

    email = input(
        f"Email [{user['email']}]: "
    ).strip() or user['email']

    print("\nAvailable Roles:")
    print("1. User")
    print("2. Admin")

    role_choice = input(
        f"Select Role [{user['role']}]: "
    ).strip()

    if role_choice == "1":
        role = "user"
    elif role_choice == "2":
        role = "admin"
    elif role_choice == "":
        role = user['role']
    else:
        print("Invalid role.")
        return

    print("\nAvailable Status:")
    print("1. Active")
    print("2. Inactive")

    status_choice = input(
        f"Select Status [{user['status']}]: "
    ).strip()

    if status_choice == "1":
        status = "active"
    elif status_choice == "2":
        status = "inactive"
    elif status_choice == "":
        status = user['status']
    else:
        print("Invalid status.")
        return

    print("\n================================")
    print("          CONFIRM CHANGES       ")
    print("================================")
    print(f"Fullname : {fullname}")
    print(f"Username : {username}")
    print(f"Email    : {email}")
    print(f"Role     : {role}")
    print(f"Status   : {status}")

    confirm = input("\nSave changes? (y/n): ").strip().lower()

    if confirm == "y" or confirm == "yes":
        success, message = update_user_admin_query(
            user_id,
            fullname,
            username,
            email,
            role,
            status
        )

        print(f"\n{message}")

    else:
        print("\nChanges cancelled.")


def delete_user_data(user_id):
    success, user = get_user_detail_query(user_id)

    if not success:
        print(f"\n{user}")
        return

    print("\n================================")
    print("            DELETE USER         ")
    print("================================")
    print(f"ID       : {user['id']}")
    print(f"Fullname : {user['fullname']}")
    print(f"Email    : {user['email']}")
    print("================================")

    confirm = input(
        "\nAre you sure you want to delete this user? (y/n): "
    ).strip().lower()

    if confirm == "y" or confirm == "yes":
        success, message = delete_user_admin_query(user_id)
        print(f"\n{message}")
    else:
        print("\nDelete cancelled.")
