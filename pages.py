from db import (
    search_user_activities,
    get_activity_by_id, register_query, login_query,
    login_admin_query, get_user_by_id, update_profile_query, change_password_query,
    chat_activity_query, get_user_activities, log_chat_history,
    get_all_users_query, get_user_detail_query, update_user_admin_query,
    delete_user_admin_query, get_notification_stats_query,
    search_users_for_notification_query, send_notification_query,
    get_user_notifications_query, count_user_notifications_query,
    get_notification_detail_query, get_all_users_rankings, get_all_activities, update_user_admin_query, search_all_users_query, search_user_activities
)
import msvcrt
import os
import requests
from dotenv import load_dotenv
from ui import (
    screen, clear_screen, header, card, table, stat_cards, progress_bar,
    menu_item, ask, confirm, show_success, show_error, show_info, pause
)

load_dotenv()

MIN_PASSWORD = 10
LEVELS = [(3000, "Gold"), (1000, "Silver"), (0, "Bronze")]
CATEGORY_LABEL = {"announcement": "Announcement", "reminder": "Reminder"}
PER_PAGE = 5

def get_level(xp):
    for min_xp, name in LEVELS:
        if xp >= min_xp:
            return name

# ============================================================
# Authentication
# ============================================================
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

# ============================================================
# User: Main Navbar 
# ============================================================
# Client-side functions for user interaction and application flow
def homepage(user):
    pesan = ""
    while True:
        ok_n, notif = get_user_notifications_query(user['id'], status="unread", limit=1)
        unread = notif[1] if ok_n else 0
        notif_label = f"Notifications ({unread} new)" if unread else "Notifications"

        screen(f"Hello, {user['fullname']}!", "CatatBot Main Menu")
        menu_item("1", "Home", "Activity summary, rank, and quick access")
        menu_item("2", "Chat", "Chatbot Appearance")
        menu_item("3", "Activity History", "View activity history")
        menu_item("4", "Rank System", "View leaderboard and levels")
        menu_item("5", notif_label, "View notification history")
        menu_item("6", "Settings", "View profile and password")
        menu_item("7", "Logout", "Sign out of account")
        if pesan:
            show_error(pesan)
            pesan = ""
        choice = input("\nChoose menu (1-7): ").strip()

        if choice == "1":
            user_home(user)
        elif choice == "2":
            chatbot_feat(user)
        elif choice == "3":
            history_activities(user)
        elif choice == "4":
            rankings(user)
        elif choice == "5":
            notification_history(user)
        elif choice == "6":
            user = user_profile(user)
        elif choice == "7":
            logout()
            break
        else:
            pesan = "Choice not valid. Please enter a number between 1-7."

# ============================================================
# User: Homepage (Main Content & Quick Access)
# ============================================================
def user_home(user):
    pesan = ""
    while True:
        ok_act, activities = get_user_activities(user['id'])
        activities = activities if ok_act else []
        total_activities = len(activities)

        ok_n, notif = get_user_notifications_query(user['id'], status="unread", limit=1)
        unread = notif[1] if ok_n else 0

        ok_u, all_users = get_all_users_rankings()
        ok_a, all_activities = get_all_activities()

        my_rank_str = "-"
        top_5_rows = []
        if ok_u and ok_a:
            notes = {u['id']: 0 for u in all_users}
            names = {u['id']: u['username'] for u in all_users}
            for a in all_activities:
                if a['user_id'] in notes:
                    notes[a['user_id']] += 1

            urutan = sorted(notes, key=lambda uid: notes[uid], reverse=True)
            if user['id'] in urutan:
                my_pos = urutan.index(user['id']) + 1
                my_rank_str = f"#{my_pos}"

            for idx, uid in enumerate(urutan[:5], start=1):
                nama_user = names[uid] + (" (You)" if uid == user['id'] else "")
                top_5_rows.append([f"#{idx}", nama_user, f"{notes[uid]} activities"])

        screen(f"Hello, {user['fullname']}!", "Keep logging your activities today!")

        stat_cards([
            ("TOTAL ACTIVITIES", total_activities),
            ("YOUR RANK", my_rank_str),
            ("NOTIF BARU", unread)
        ], w=20)

        print("\n[ Recent Activities ]")
        act_rows = [
            [str(i), a['description'], a['duration'], str(a['created_at'])[:16]]
            for i, a in enumerate(activities[:4], start=1)
        ]
        if act_rows:
            table(["No", "Description", "Duration", "Time"], act_rows, [3, 28, 12, 16])
        else:
            show_info("No activities recorded yet.")

        print("\n[ User Leaderboard (Top 5) ]")
        if top_5_rows:
            table(["Rank", "User", "Total"], top_5_rows, [6, 28, 16])
        else:
            show_info("Leaderboard data is not available yet.")

        print("\nQuick Access Sidebar:")
        menu_item("1", "Start Chat Now", "Log a new activity")
        menu_item("2", "View All Activities", "Go to activity history")
        menu_item("3", "View Leaderboard", "Go to rank system")
        menu_item("4", "Notifications", f"{unread} unread notifications")
        menu_item("0", "Back to Navbar", "Return to main navigation")

        if pesan:
            show_error(pesan)
            pesan = ""

        choice = input("\nChoose a part (0-4): ").strip()

        if choice == "1":
            chatbot_feat(user)
        elif choice == "2":
            history_activities(user)
        elif choice == "3":
            rankings(user)
        elif choice == "4":
            notification_history(user)
        elif choice == "0":
            return
        else:
            pesan = "Choice not valid. Please enter a number between 0-4."


# ============================================================
# Profile (dipakai user dan admin)
# ============================================================
def profile_menu(person, title, back_label):
    person_id = person['id']
    pesan = ""
    while True:
        ok, current = get_user_by_id(person_id)
        if not ok:
            show_error(current)
            pause()
            return person
        person = current
        screen(title, "Manage your profile and account security")
        card("My Profile", [
            f"Full name    : {person['fullname']}",
            f"Username     : {person['username']}",
            f"Email        : {person['email']}",
        ], bullet="")
        print()
        menu_item("1", "Edit Profile", "Change name, username, email")
        menu_item("2", "Change Password", "Update your account password")
        menu_item("3", back_label)
        if pesan:
            show_error(pesan)
            pesan = ""
        choice = input("\nChoose menu (1-3): ").strip()

        if choice == "1":
            person = edit_profile(person)
        elif choice == "2":
            person = change_password(person)
        elif choice == "3":
            return person
        else:
            pesan = "Choice not valid."

            print("\nYou have entered the number incorrectly.")
            retry = str(input("Try Again? (y/n): ")).strip().lower()
            if retry == "y" or retry == "yes":
                continue

def user_profile(user):
    '''Manage user profile, allowing them to view and edit their information.'''
    return profile_menu(user, "Settings", "Back to Menu")


def admin_profile(admin):
    '''Manage admin profile, allowing them to view and edit their information.'''
    return profile_menu(admin, "Admin Profile", "Back to Admin Navbar")


def edit_profile(person):
    screen("Edit Profile", "Leave blank to keep current value")
    fullname = ask("New name") or person['fullname']
    username = ask("New username") or person['username']
    new_email = ask("New email").strip()
    email = new_email or person['email']
    if new_email and not new_email.lower().endswith(("@gmail.com", "@yahoo.com", "@outlook.com")):
        show_error("Failed to update profile. Email must end with @gmail.com, @yahoo.com, or @outlook.com.")
        pause()
        return person
    success, msg = update_profile_query(person['id'], fullname, username, email)
    (show_success if success else show_error)(msg)
    pause()
    if success:
        ok, updated = get_user_by_id(person['id'])
        if ok:
            return updated
    return person


def change_password(person):
    while True:
        screen("Change the password", f"Minimum of change password is {MIN_PASSWORD} characters | Leave the old password blank to cancel")
        old_password = input_password(f"{'Old Password'.ljust(18)}: ").strip()
        if old_password == "":
            return person
        new_password = input_password(f"{'New Password'.ljust(18)}: ").strip()
        confirm_password = input_password(f"{'Confirm Password'.ljust(18)}: ").strip()

        valid, msg_valid = password_validation(new_password)
        if not valid:
            show_error(msg_valid)
            pause()
            continue

        if new_password != confirm_password:
            show_error("Confirm password does not match the new password.")
            pause()
            continue

        if new_password == old_password:
            show_error("New password must be different from the old password.")
            pause()
            continue

        success, message = change_password_query(person['id'], old_password, new_password)
        (show_success if success else show_error)(message)
        pause()
        if success:
            ok, updated = get_user_by_id(person['id'])
            if ok:
                return updated
            return person


# ============================================================
# User: Chatbot
# ============================================================
def chatbot_feat(user):
    API = os.getenv("API_KEY")
    model = "gemini-flash-lite-latest"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    if not API:
        screen("Starting the chat")
        show_error("API key is not set. Please set API_KEY in .env.")
        pause()
        return
    while True:
        screen("Start Chat", "Tell us your activity, CatatBot will record it.")
        show_info("What would you like to do / have you done today and tomorrow?")
        user_input = ask("You")
        show_info("How long did you spend on it? (e.g., 1 hour 30 minutes)")
        duration_input = ask("Duration")
        if not user_input and not duration_input:
            show_error("Activity and duration cannot be empty.")
            pause()
            continue
        elif not user_input or not duration_input:
            show_error("Activity or duration cannot be empty.")
            pause()
            continue
        obj = {
            "contents": [{
                "parts": [{
                    "text": (
                        f"If the user report is not about a daily activity, task, or productivity, "
                        f"reply strictly with 'INVALID_TOPIC' and nothing else. "
                        f"otherwise, reply strictly in this exact format without any extra text: "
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
                print()
                card("CatatBot", [answer], bullet="")
                if answer == "INVALID_TOPIC":
                    show_error("Please enter a valid daily activity or task.")
                    pause()
                    continue
                history_success, history_msg = chat_activity_query(user['id'], user_input, duration_input)
                if not history_success:
                    show_error(f"Failed to log activity: {history_msg}")
                else:
                    log_chat_history(history_msg)
                    show_success("Your activity has been recorded! +10 XP")
            else:
                show_error("Sorry, CatatBot could not reply. Please try again.")
                if confirm("Try again?"):
                    continue
            if confirm("Log another activity?"):
                continue
            break
        elif res.status_code == 429:
            show_error("API rate limit exceeded. Please wait a moment and try again.")
            pause()
            break
        else:
            show_error(f"Failed to contact API. Status code: {res.status_code}")
            pause()
            break

# ============================================================
# User: History Activities
# ============================================================
def history_activities(user):
    pesan = ""
    keyword = ""
    page = 1
    while True:
        if keyword:
            ok, activities = search_user_activities(user['id'], keyword)
        else:
            ok, activities = get_user_activities(user['id'])
        if not ok:
            show_error(f"Failed to load activities: {activities}")
            pause()
            return

        total = len(activities)
        total_pages = max(1, (total + PER_PAGE - 1) // PER_PAGE)
        page = max(1, min(page, total_pages))
        start = (page - 1) * PER_PAGE
        end = min(start + PER_PAGE, total)
        page_activities = activities[start:end]

        screen("Activity History", "All notes you have created")
        if keyword:
            show_info(f"Search: {keyword}")
        rows = [[str(i), a['description'], a['duration'], str(a['created_at'])[:16]]
                for i, a in enumerate(page_activities, start=start + 1)]
        table(["No", "Description", "Duration", "Recorded At"], rows, [3, 30, 14, 16])
        if total > 0:
            show_info(f"Showing {start + 1}-{end} of {total}  |  Page {page}/{total_pages}")
        if page < total_pages:
            print("[N] Next Page  ", end="")
        if page > 1:
            print("[P] Previous Page  ", end="")
        print("[S] Search  [R] Reset")

        if pesan:
            show_error(pesan)
            pesan = ""
        choice = input("\nEnter number to view details (N/P/S/R, Enter to go back): ").strip().lower()
        if choice == "":
            return
        elif choice == "n":
            if page < total_pages:
                page += 1
            else:
                pesan = "Already on the last page."
        elif choice == "p":
            if page > 1:
                page -= 1
            else:
                pesan = "Already on the first page."
        elif choice == "s":
            keyword = ask("Search description")
            page = 1
        elif choice == "r":
            keyword = ""
            page = 1
        elif choice.isdigit() and 1 <= int(choice) <= total:
            detail_activity(activities[int(choice) - 1]['id'])
        else:
            pesan = "Invalid activity number."


def detail_activity(activity_id):
    ok, activity = get_activity_by_id(activity_id)
    if not ok:
        show_error(f"Failed to load details: {activity}")
        pause()
        return
    screen("Activity Details")
    card("Note", [
        f"Description : {activity['description']}",
        f"Duration    : {activity['duration']}",
        f"Recorded    : {activity['created_at']}",
    ], bullet="")
    pause("Press Enter to go back...")


# ============================================================
# User: Rankings
# ============================================================
def rankings(user):
    ok_u, users = get_all_users_rankings()
    ok_a, activities = get_all_activities()
    if not ok_u or not ok_a:
        show_error("Failed to load ranking data.")
        pause()
        return

    notes, names = {}, {}
    for u in users:
        notes[u['id']] = 0
        names[u['id']] = u['username']
    for a in activities:
        if a['user_id'] in notes:
            notes[a['user_id']] += 1

    urutan = sorted(notes, key=lambda uid: notes[uid], reverse=True)
    my_id = user['id']
    my_xp = notes.get(my_id, 0) * 10
    my_pos = urutan.index(my_id) + 1 if my_id in notes else None

    screen("Rank System", "Every note brings you one step closer.")
    stat_cards([("MY RANK", f"#{my_pos}" if my_pos else "-"),
                ("TOTAL XP", f"{my_xp} XP"), ("LEVEL", get_level(my_xp))])

    berikutnya = [(m, n) for m, n in LEVELS if m > my_xp]
    if berikutnya:
        target_xp, target_name = berikutnya[-1]
        print(f"\nMenuju {target_name}  {progress_bar(my_xp, target_xp)}  {my_xp}/{target_xp} XP")
    else:
        print("\nMaximum level reached!")

    def baris(rank, uid):
        xp = notes[uid] * 10
        nama = names[uid] + (" (You)" if uid == my_id else "")
        return [str(rank), nama, str(notes[uid]), f"{xp} XP", get_level(xp)]

    rows = [baris(i, uid) for i, uid in enumerate(urutan[:10], start=1)]
    if my_pos and my_pos > 10:
        rows.append(baris(my_pos, my_id))

    print("\nLeaderboard")
    table(["Rank", "User", "Notes", "XP", "Level"], rows, [4, 20, 8, 10, 8])
    print()
    card("Earn more points", ["Create a new note  +10 XP"])
    pause("Press Enter to go back...")

# ============================================================
# User: Notification History
# ============================================================

def notification_history(user):
    user_id = user['id']
    keyword = ""
    page = 1
    pesan = ""

    while True:
        _, total_received = count_user_notifications_query(user_id)

        ok, result = get_user_notifications_query(
            user_id,
            keyword=keyword or None,
            limit=PER_PAGE,
            offset=(page - 1) * PER_PAGE
        )

        if not ok:
            show_error(result)
            pause()
            return

        rows_db, total = result

        total_pages = max(1, (total + PER_PAGE - 1) // PER_PAGE)
        page = max(1, min(page, total_pages))

        screen("Notification History", "All notifications you have received")

        if keyword:
            show_info(f"Search: {keyword}")

        rows = [
            [
                str(i),
                n['title'] + " - " + n['message'],
                CATEGORY_LABEL.get(n['category'], n['category']),
                str(n['created_at'])[:16],
                "Read" if n['is_read'] else "Unread"
            ]
            for i, n in enumerate(
                rows_db,
                start=(page - 1) * PER_PAGE + 1
            )
        ]

        table(
            ["No", "Notification", "Category", "Date", "Status"],
            rows,
            [3, 28, 13, 16, 9]
        )

        if total > 0:
            start = (page - 1) * PER_PAGE + 1
            end = min(page * PER_PAGE, total)
            show_info(
                f"Showing {start}-{end} of {total} "
                f"| Page {page}/{total_pages}"
            )
        else:
            show_info("No notifications found.")

        if page < total_pages:
            print("[N] Next Page  ", end="")
        if page > 1:
            print("[P] Previous Page  ", end="")

        print("[S] Search  [R] Reset")
        print("[V] View Detail  [B] Back")

        if pesan:
            show_error(pesan)
            pesan = ""

        choice = input(
            "\nEnter number to view detail (N/P/S/R/V/B): "
        ).strip().lower()

        if choice == "":
            return

        elif choice == "n":
            if page < total_pages:
                page += 1
            else:
                pesan = "Already on the last page."

        elif choice == "p":
            if page > 1:
                page -= 1
            else:
                pesan = "Already on the first page."

        elif choice == "s":
            keyword = ask("Search notification")
            page = 1

        elif choice == "r":
            keyword = ""
            page = 1

        elif choice == "v":
            nomor = ask("Notification number")
            idx = (
                int(nomor) - (page - 1) * PER_PAGE
                if nomor.isdigit()
                else 0
            )

            if 1 <= idx <= len(rows_db):
                notification_detail(
                    rows_db[idx - 1]['id'],
                    user_id
                )
            else:
                pesan = "Number not found on this page."

        elif choice == "b":
            return

        else:
            pesan = "Invalid choice."


def notification_detail(notification_id, user_id):
    ok, n = get_notification_detail_query(notification_id, user_id)
    if not ok:
        show_error(n)
        pause()
        return
    screen("Notification Details")
    card(n['title'], [
        f"Kategori : {CATEGORY_LABEL.get(n['category'], n['category'])}",
        f"Tanggal  : {n['created_at']}",
    ], bullet="")
    print()
    card("Pesan", [n['message']], bullet="")
    pause("Press Enter to go back...")

def _row_val(row, key, default=None):
    try:
        val = row[key]
        return default if val is None else val
    except (KeyError, IndexError, TypeError):
        return default


# ============================================================
# Admin: Beranda (Konten Utama & Akses Cepat)
# ============================================================
def admin_dashboard(admin):
    pesan = ""
    while True:
        ok_stats, stats = get_notification_stats_query()
        total_users = stats['total_users'] if ok_stats else 0
        active_users = stats['active_users'] if ok_stats else 0

        ok_act, all_activities = get_all_activities()
        all_activities = list(all_activities) if ok_act and all_activities else []
        total_activities = len(all_activities)

        ok_u, all_users = get_all_users_query()
        user_map = {
            _row_val(u, 'id'): _row_val(u, 'fullname', f"User #{_row_val(u, 'id')}")
            for u in (all_users or [])
        } if ok_u else {}

        screen(f"Hello, {_row_val(admin, 'fullname', 'Admin')}!", "Manage users and monitor CatatBot activity.")

        stat_cards([
            ("TOTAL USER", f"{total_users} akun"),
            ("USER AKTIF", f"{active_users}/{total_users}"),
            ("TOTAL ACTIVITIES", total_activities),
        ], w=20)

        print("\n[ Recent Activities ]")
        terbaru = sorted(all_activities, key=lambda x: str(_row_val(x, 'created_at', '')), reverse=True)[:4]
        if terbaru:
            rows_act = [
                [
                    str(i),
                    user_map.get(_row_val(a, 'user_id'), f"User #{_row_val(a, 'user_id')}"),
                    str(_row_val(a, 'description', '')),
                    str(_row_val(a, 'created_at', ''))[:16]
                ]
                for i, a in enumerate(terbaru, start=1)
            ]
            table(["No", "User", "Activity", "Time"], rows_act, [3, 16, 26, 16])
        else:
            show_info("No activities recorded yet.")

        print("\nAkses Cepat Bagian:")
        menu_item("1", "User Management", "View, edit, or delete user accounts")
        menu_item("2", "Manage Notifications", "Send announcements or reminders to users")
        menu_item("3", "View All Activities", "Display all user activity logs")
        menu_item("0", "Back to Admin Navbar", "Return to main admin navigation")

        if pesan:
            show_error(pesan)
            pesan = ""

        choice = input("\nChoose a part (0-3): ").strip()

        if choice == "1":
            manage_user_data_page(_row_val(admin, 'id'))
        elif choice == "2":
            manage_notifications_page(_row_val(admin, 'id'))
        elif choice == "3":
            all_activities_admin_view(all_activities, user_map)
        elif choice == "0":
            return
        else:
            pesan = "Invalid choice. Enter a number 0-3."


def all_activities_admin_view(all_activities, user_map):
    '''Halaman detail untuk melihat seluruh aktivitas pengguna (pintasan "Lihat Semua").'''
    screen("All User Activities", "All activity logs recorded in CatatBot")
    terurut = sorted(all_activities, key=lambda x: str(_row_val(x, 'created_at', '')), reverse=True)
    if terurut:
        rows = [
            [
                str(i),
                user_map.get(_row_val(a, 'user_id'), f"User #{_row_val(a, 'user_id')}"),
                str(_row_val(a, 'description', '')),
                str(_row_val(a, 'duration', '')),
                str(_row_val(a, 'created_at', ''))[:16]
            ]
            for i, a in enumerate(terurut, start=1)
        ]
        table(["No", "User", "Description", "Duration", "Time"], rows, [3, 15, 24, 10, 16])
    else:
        show_info("No activities recorded yet.")
    pause("Press Enter to return to Admin Home...")
    
# ============================================================
# Admin: Dashboard - Admin Main Navigation
# ============================================================

def dashboard(admin):
    pesan = ""
    while True:
        screen("Panel Admin", f"Halo, {admin['fullname']} (Administrator)")
        menu_item("1", "Home", "Stats summary, hourly chart, & recent activities")
        menu_item("2", "Manage Users", "View, edit, and delete user accounts")
        menu_item("3", "Manage Notifications", "Send announcements and reminders")
        menu_item("4", "Settings", "Admin profile and password")
        menu_item("5", "Logout", "Sign out of dashboard")
        if pesan:
            show_error(pesan)
            pesan = ""
        choice = input("\nChoose Menu (1-5): ").strip()

        if choice == "1":
            admin_dashboard(admin)
        elif choice == "2":
            manage_user_data_page(admin['id'])
        elif choice == "3":
            manage_notifications_page(admin['id'])
        elif choice == "4":
            admin = admin_profile(admin)
        elif choice == "5":
            logout()
            break
        else:
            pesan = "Invalid choice. Enter a number 1-5."


# ============================================================
# Admin: Manage Users
# ============================================================
SORT_FIELDS = {"1": "id", "2": "username", "3": "role"}

def sort_value(u, sort_by):
    if sort_by == "username":
        return u['username'].lower()
    elif sort_by == "role":
        return (u['role'], u['id'])
    else:
        return u['id']

def sort_users(users, sort_by, descending):
    data = list(users)
    for i in range(1, len(data)):
        current = data[i]
        current_value = sort_value(current, sort_by)
        j = i - 1
        while j >= 0:
            other_value = sort_value(data[j], sort_by)
            if descending:
                must_move = other_value < current_value
            else:
                must_move = other_value > current_value
            if not must_move:
                break
            data[j + 1] = data[j]
            j -= 1
        data[j + 1] = current
    return data

def manage_user_data_page(admin_id=None):
    keyword = ""
    page = 1
    pesan = ""
    sort_by = "id"
    descending = False
    while True:
        success, users = get_all_users_query()
        if not success:
            show_error(users)
            pause()
            return
        search_ok, users = search_all_users_query(keyword)
        if not search_ok:
            show_error(users)
            pause()
            return
        
        users = sort_users(users, sort_by, descending)

        total = len(users)
        total_pages = max(1, (total + PER_PAGE - 1) // PER_PAGE)
        page = max(1, min(page, total_pages))
        start = (page - 1) * PER_PAGE
        end = min(start + PER_PAGE, total)
        page_users = users[start:end]

        screen("Manage Users", "Manage CatatBot user data")
        rows = [[str(u['id']), u['fullname'], u['username'], u['role'],
        u['status'], str(u['total_activities'])] for u in page_users]
        print("\nUser List" + (f"  (search: {keyword})" if keyword else ""))
        table(["ID", "Name", "Username", "Role", "Status", "Notes"], rows, [4, 16, 14, 7, 9, 7])
        print()
        if total > 0:
            show_info(f"Showing {start + 1}-{end} of {total}  |  Page {page}/{total_pages}")
        print()
        if page < total_pages:
            menu_item("N", "Next Page")
        if page > 1:
            menu_item("P", "Previous Page")
        menu_item("1", "View User Details")
        menu_item("2", "Edit User")
        menu_item("3", "Delete User")
        menu_item("4", "Search User")
        menu_item("5", "Search Reset")
        menu_item("6", "Sort Users")
        menu_item("7", "Back to Previous Menu")
        if pesan:
            show_error(pesan)
            pesan = ""
        choice = input("\nChoose menu (1-6): ").strip().lower()
        if choice == "n":
            if page < total_pages:
                page += 1
            else:
                pesan = "Already on the last page."
        elif choice == "p":
            if page > 1:
                page -= 1
            else:
                pesan = "Already on the first page."
        elif choice in ("1", "2", "3"):
            try:
                user_id = int(ask("ID User"))
            except ValueError:
                pesan = "Invalid user ID."
                continue
            if choice == "1":
                view_user_detail(user_id)
            elif choice == "2":
                edit_user_data(user_id)
            else:
                if admin_id is not None and user_id == admin_id:
                    pesan = "You cannot delete your own admin account."
                else:
                    delete_user_data(user_id)
        elif choice == "4":
            keyword = ask("Name/username/email")
            page = 1
        elif choice == "5":
            keyword = ""
            page = 1
        elif choice == "6":
            print("\nSort by:")
            menu_item("1", "ID")
            menu_item("2", "Username")
            menu_item("3", "Role")
            pilih_sort = ask("Choose sort field (1-3)").strip()
            if pilih_sort not in SORT_FIELDS:
                pesan = "Invalid sort option."
                continue
            urutan = ask("Order (A = Ascending, D = Descending)").strip().lower()
            if urutan not in ("a", "d"):
                pesan = "Invalid sort order."
                continue
            sort_by = SORT_FIELDS[pilih_sort]
            descending = (urutan == "d")
            page = 1
        elif choice == "7":
            return
        else:
            pesan = "Invalid choice."

            
def view_user_detail(user_id):
    success, user = get_user_detail_query(user_id)
    if not success:
        show_error(user)
        pause()
        return
    screen("Detail User")
    card(f"{user['fullname']}", [
        f"ID User        : {user['id']}",
        f"Username       : {user['username']}",
        f"Email          : {user['email']}",
        f"Role           : {user['role']}",
        f"Status         : {user['status']}",
        f"Total Notes    : {user['total_activities']}",
        f"Dibuat         : {user['created_at']}",
        f"Diperbarui     : {user['updated_at']}",
    ], bullet="")
    pause("Press Enter to go back...")


def choose_option(label, opsi, sekarang):
    print(f"\n{label}:")
    for k, v in opsi.items():
        print(f"  {k}. {v.capitalize()}")
    jawab = ask(f"Choose [{sekarang}]")
    if jawab == "":
        return sekarang
    return opsi.get(jawab)

def edit_user_data(user_id):
    success, user = get_user_detail_query(user_id)
    if not success:
        show_error(user)
        pause()
        return

    screen("Edit User", "Leave blank to keep current value")
    card("Current Data", [
        f"User ID  : {user['id']} (cannot be changed)",
        f"Name     : {user['fullname']}",
        f"Username : {user['username']}",
        f"Email    : {user['email']}",
        f"Role     : {user['role']}",
        f"Status   : {user['status']}",
    ], bullet="")
    print()
    fullname = ask("Full name") or user['fullname']
    username = ask("Username") or user['username']
    email = ask("Email") or user['email']

    role = choose_option("Role", {"1": "user", "2": "admin"}, user['role'])
    if role is None:
        show_error("Invalid role.")
        pause()
        return
    status = choose_option("Status", {"1": "active", "2": "inactive"}, user['status'])
    if status is None:
        show_error("Invalid status.")
        pause()
        return

    print()
    card("Change Confirmation", [
        f"Name     : {fullname}",
        f"Username : {username}",
        f"Email    : {email}",
        f"Role     : {role}",
        f"Status   : {status}",
    ], bullet="")

    if confirm("Save changes?"):
        success, message = update_user_admin_query(user_id, fullname, username, email, role, status)
        (show_success if success else show_error)(message)
    else:
        show_info("Changes cancelled.")
    pause()


def delete_user_data(user_id):
    success, user = get_user_detail_query(user_id)
    if not success:
        show_error(user)
        pause()
        return

    screen("Delete User", "This action cannot be undone")
    card("User to be deleted", [
        f"ID    : {user['id']}",
        f"Name  : {user['fullname']}",
        f"Email : {user['email']}",
    ], bullet="")

    if confirm("Are you sure you want to delete this user?"):
        success, message = delete_user_admin_query(user_id)
        (show_success if success else show_error)(message)
    else:
        show_info("Deletion cancelled.")
    pause()


# ============================================================
# Admin: Manage Notifications
# ============================================================
def manage_notifications_page(admin_id):
    keyword = ""
    page = 1
    pesan = ""
    while True:
        ok, stats = get_notification_stats_query()
        if not ok:
            show_error(stats)
            pause()
            return
        ok, users = search_users_for_notification_query(keyword)
        if not ok:
            show_error(users)
            pause()
            return

        total = len(users)
        total_pages = max(1, (total + PER_PAGE - 1) // PER_PAGE)
        page = max(1, min(page, total_pages))
        start = (page - 1) * PER_PAGE
        end = min(start + PER_PAGE, total)
        page_users = users[start:end]

        screen("Manage Notifications", "Send announcements and reminders to users")
        stat_cards([("TOTAL USER", stats['total_users']), ("USER AKTIF", stats['active_users'])])
        print("\nUser List" + (f"  (search: {keyword})" if keyword else ""))
        rows = [[str(u['id']), u['fullname'], u['email'], u['status']] for u in page_users]
        table(["ID", "User", "Email", "Status"], rows, [4, 18, 28, 9])
        print()
        if page < total_pages:
            menu_item("N", "Next Page")
        if page > 1:
            menu_item("P", "Previous Page")
        menu_item("1", "Add Notification", "Send to all active users")
        menu_item("2", "Personal Notification", "Send to a single user")
        menu_item("3", "Search User")
        menu_item("4", "Search Reset")
        menu_item("5", "Back to Previous Menu")
        if pesan:
            show_error(pesan)
            pesan = ""
        choice = input("\nChoose menu (1-5): ").strip().lower()

        if choice == "n":
            if page < total_pages:
                page += 1
            else:
                pesan = "Already on the last page."
        elif choice == "p":
            if page > 1:
                page -= 1
            else:
                pesan = "Already on the first page."
        elif choice == "1":
            add_notification_form(admin_id)
        elif choice == "2":
            personal_notification_form(admin_id)
        elif choice == "3":
            keyword = ask("Name/username/email")
            page = 1
        elif choice == "4":
            keyword = ""
            page = 1
        elif choice == "5":
            return
        else:
            pesan = "Invalid choice."

def compose_notification():
    print("\nKategori:")
    print("  1. Announcement")
    print("  2. Reminder")
    cat_choice = ask("Choose (1/2)")
    if cat_choice == "1":
        category = "announcement"
    elif cat_choice == "2":
        category = "reminder"
    else:
        show_error("Invalid category.")
        return None

    title = ask("Judul")
    message = ask("Pesan")
    if not title or not message:
        show_error("Title and message cannot be empty.")
        return None
    return title, message, category


def add_notification_form(admin_id):
    screen("Add Notification", "Recipients: all active users")
    data = compose_notification()
    if not data:
        pause()
        return
    title, message, category = data

    if confirm("Send notification?"):
        success, msg = send_notification_query(admin_id, title, message, category)
        (show_success if success else show_error)(msg)
    else:
        show_info("Cancelled.")
    pause()

def personal_notification_form(admin_id):
    screen("Personal Notification", "Send notification to a single user")
    try:
        user_id = int(ask("ID User"))
    except ValueError:
        show_error("Invalid user ID.")
        pause()
        return

    ok, users = search_users_for_notification_query("")
    target = None
    if ok:
        for u in users:
            if u['id'] == user_id:
                target = u
                break
    if not target:
        show_error("User not found.")
        pause()
        return

    print()
    card("Recipient", [f"Name  : {target['fullname']}", f"Email : {target['email']}"], bullet="")

    data = compose_notification()
    if not data:
        pause()
        return
    title, message, category = data

    if confirm("Send notification?"):
        success, msg = send_notification_query(admin_id, title, message, category, user_id=user_id)
        (show_success if success else show_error)(msg)
    else:
        show_info("Cancelled.")
        pause()
