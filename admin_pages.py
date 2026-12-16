from db import (
    get_notification_stats_query, get_all_activities, get_all_users_query,  search_all_users_query, get_user_detail_query, delete_user_admin_query, update_user_admin_query, search_users_for_notification_query, send_notification_query, get_user_by_id, change_password_query, update_profile_query
)
from ui import (
    menu_item, show_info, screen, pause, stat_cards, show_error, table, ask, card, confirm, show_success
)
from auth import (
    logout, MIN_PASSWORD, input_password, password_validation
)
from searchLogic import (
    binarySearchalgorithmUser, PER_PAGE                     
)


def _row_val(row, key, default=None):
    try:
        val = row[key]
        return default if val is None else val
    except (KeyError, IndexError, TypeError):
        return default

# ============================================================
# Admin: Dashboard (Main Content & Quick Access)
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
# Admin: Manage Profile Account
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

def admin_profile(admin):
    '''Manage admin profile, allowing them to view and edit their information.'''
    return profile_menu(admin, "Admin Profile", "Back to Admin Navbar")

# ============================================================
# Admin: Manage Users
# ============================================================
def manage_user_data_page(admin_id=None):
    keyword = ""
    page = 1
    pesan = ""
    while True:
        success, all_users = get_all_users_query()
        if not success:
            show_error(all_users)
            pause()
            return
        search_ok, all_users = search_all_users_query(keyword)
        if not search_ok:
            show_error(all_users)
            pause()
            return

        if keyword:
            users = binarySearchalgorithmUser(all_users, keyword, key="username") or binarySearchalgorithmUser(all_users, keyword, key="email") or binarySearchalgorithmUser(all_users, keyword, key="fullname")
        else:
            users = all_users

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
        menu_item("6", "Back to Previous Menu")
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
        ok, all_users = search_users_for_notification_query(keyword)
        if not ok:
            show_error(all_users)
            pause()
            return

        if keyword:
            users = binarySearchalgorithmUser(all_users, keyword, key="username") or binarySearchalgorithmUser(all_users, keyword, key="email") or binarySearchalgorithmUser(all_users, keyword, key="fullname")
        else:
            users = all_users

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