from db import (
    search_user_activities,
    get_activity_by_id,get_user_by_id, update_profile_query, change_password_query,
    chat_activity_query, get_user_activities, log_chat_history,
    get_user_notifications_query, count_user_notifications_query,
    get_notification_detail_query, get_all_users_rankings, get_all_activities, search_user_activities
)
from auth import (
    logout, input_password, password_validation, MIN_PASSWORD
)
from searchLogic import (
    binarySearchalgorithmUser, PER_PAGE
)
import os
import requests
from dotenv import load_dotenv
from ui import (
    screen, card, table, stat_cards, progress_bar,
    menu_item, ask, confirm, show_success, show_error, show_info, pause
)
from searchLogic import binarySearchalgorithm

load_dotenv()

# ============================================================
# Information of stats logic
# ============================================================
LEVELS = [(3000, "Gold"), (1000, "Silver"), (0, "Bronze")]
CATEGORY_LABEL = {"announcement": "Announcement", "reminder": "Reminder"}

def get_level(xp):
    for min_xp, name in LEVELS:
        if xp >= min_xp:
            return name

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
# Manage user profile account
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
            ok, user_activities = search_user_activities(user['id'], keyword)
        else:
            ok, user_activities = get_user_activities(user['id'])
        if not ok:
            show_error(f"Failed to load activities: {user_activities}")
            pause()
            return

        if keyword:
            activities = binarySearchalgorithmUser(user_activities, keyword, key="description")
        else:
            activities = user_activities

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
        if keyword:
            ok, result = get_user_notifications_query(
                user_id,
                keyword=None,
                limit=1000,
                offset=0
            )
            if not ok:
                show_error(result)
                pause()
                return
            all_notifs, _ = result
            rows_db = (
                binarySearchalgorithm(all_notifs, keyword, key="title")
                or binarySearchalgorithm(all_notifs, keyword, key="message")
            )
            total = len(rows_db)
        else:
            ok, result = get_user_notifications_query(
                user_id,
                keyword=None,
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
