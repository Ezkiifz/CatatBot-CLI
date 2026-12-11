from db import (
    get_activity_by_id, register_query, login_query, forgot_pass_query,
    login_admin_query, get_user_by_id, update_profile_query, change_password_query,
    chat_activity_query, get_user_activities, log_chat_history,
    get_all_users_query, get_user_detail_query, update_user_admin_query,
    delete_user_admin_query, get_notification_stats_query,
    search_users_for_notification_query, send_notification_query,
    get_user_notifications_query, count_user_notifications_query,
    get_notification_detail_query, get_all_users_rankings, get_all_activities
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
CATEGORY_LABEL = {"announcement": "Pemberitahuan", "reminder": "Pengingat"}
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
    header("Welcome Back!", "Login untuk melanjutkan aktivitasmu")
    print()
    email = ask("Email")
    password = input_password(f"{'Password'.ljust(18)}: ").strip()

    success_user, user_login = login_query(email, password)
    if success_user and user_login:
        show_success(f"Selamat datang, {user_login['fullname']}!")
        pause("Tekan Enter untuk masuk ke CatatBot...")
        navbar(user_login)
        return user_login

    success_admin, admin_login = login_admin_query(email, password)
    if success_admin and admin_login:
        show_success(f"Selamat datang, {admin_login['fullname']}! (Admin)")
        pause("Tekan Enter untuk masuk ke Dashboard...")
        dashboard(admin_login)
        return admin_login

    show_error("Email atau password salah.")
    return None


def register():
    clear_screen()
    header("Create Account", "Daftar dan mulai catat aktivitasmu bersama CatatBot")
    print()
    fullname = ask("Nama lengkap")
    username = ask("Username")
    email = ask("Email")

    while True:
        show_info(f"(Minimal {MIN_PASSWORD} karakter)")
        password = input_password(f"{'Password'.ljust(18)}: ").strip()
        ok, msg = password_validation(password)
        if not ok:
            show_error(msg)
            continue
        confirm_pw = input_password(f"{'Konfirmasi password'.ljust(18)}: ").strip()
        if confirm_pw != password:
            show_error("Konfirmasi password tidak sama. Coba lagi.")
            continue
        break

    success, message = register_query(fullname, username, email, password)
    if success:
        show_success(f"{message}. Selamat datang, {fullname}!")
        show_info("Silakan pilih Login untuk masuk.")
    else:
        show_error(message)


def forgot_password():
    email = input("Input your email address  : ").strip()
    new_password = input_password("Input new password      : ").strip()
    success, msg = forgot_pass_query(new_password, email)
    print(msg)
    if success:
        login()


def logout():
    show_success("Logout berhasil. Kembali ke menu utama...")
    return None


# ============================================================
# User: Navbar Utama
# ============================================================
def navbar(user):
    pesan = ""
# Client-side functions for user interaction and application flow
def homepage(user):
    while True:
        ok_n, notif = get_user_notifications_query(user['id'], status="unread", limit=1)
        unread = notif[1] if ok_n else 0
        notif_label = f"Notifikasi ({unread} baru)" if unread else "Notifikasi"

        screen(f"Halo, {user['fullname']}!", "Menu utama CatatBot")
        menu_item("1", "Beranda", "Ringkasan aktivitas, rank, dan akses cepat")
        menu_item("2", "Mulai Chat", "Tampilan Chatbot")
        menu_item("3", "Riwayat Aktivitas", "Tampilan riwayat aktivitas")
        menu_item("4", "Sistem Rank", "Tampilan papan peringkat dan level")
        menu_item("5", notif_label, "Tampilan riwayat notifikasi")
        menu_item("6", "Settings", "Tampilan profil dan password")
        menu_item("7", "Logout", "Keluar dari akun")
        if pesan:
            show_error(pesan)
            pesan = ""
        choice = input("\nPilih menu (1-7): ").strip()

        if choice == "1":
            beranda(user)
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
            pesan = "Pilihan tidak valid. Masukkan angka 1-7."

# ============================================================
# User: Beranda (Konten Utama & Pintasan Bagian)
# ============================================================
def beranda(user):
    pesan = ""
    while True:
        ok_act, activities = get_user_activities(user['id'])
        activities = activities if ok_act else []
        total_aktivitas = len(activities)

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
                nama_user = names[uid] + (" (Kamu)" if uid == user['id'] else "")
                top_5_rows.append([f"#{idx}", nama_user, f"{notes[uid]} aktivitas"])

        screen(f"Halo, {user['fullname']}!", "Semangat mencatat aktivitas hari ini!")

        stat_cards([
            ("TOTAL AKTIVITAS", total_aktivitas),
            ("RANK KAMU", my_rank_str),
            ("NOTIF BARU", unread)
        ], w=20)

        print("\n[ Aktivitas Terakhir ]")
        act_rows = [
            [str(i), a['description'], a['duration'], str(a['created_at'])[:16]]
            for i, a in enumerate(activities[:4], start=1)
        ]
        if act_rows:
            table(["No", "Deskripsi", "Durasi", "Waktu"], act_rows, [3, 28, 12, 16])
        else:
            show_info("Belum ada aktivitas yang dicatat.")

        print("\n[ Peringkat Pengguna (Top 5) ]")
        if top_5_rows:
            table(["Rank", "Pengguna", "Total"], top_5_rows, [6, 28, 16])
        else:
            show_info("Data peringkat belum tersedia.")

        print("\nAkses Cepat Bagian:")
        menu_item("1", "Mulai Chat Sekarang", "Catat aktivitas baru")
        menu_item("2", "Lihat Semua Aktivitas", "Ke riwayat aktivitas")
        menu_item("3", "Lihat Leaderboard", "Ke sistem rank")
        menu_item("4", "Notifikasi", f"{unread} notifikasi belum dibaca")
        menu_item("0", "Kembali ke Navbar", "Kembali ke navigasi utama")

        if pesan:
            show_error(pesan)
            pesan = ""

        choice = input("\nPilih bagian (0-4): ").strip()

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
            pesan = "Pilihan tidak valid. Masukkan angka 0-4."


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
        screen(title, "Kelola profil dan keamanan akunmu")
        card("Profil Saya", [
            f"Nama lengkap : {person['fullname']}",
            f"Username     : {person['username']}",
            f"Email        : {person['email']}",
        ], bullet="")
        print()
        menu_item("1", "Edit Profil", "Ubah nama, username, email")
        menu_item("2", "Ganti Password", "Perbarui password akunmu")
        menu_item("3", back_label)
        if pesan:
            show_error(pesan)
            pesan = ""
        choice = input("\nPilih menu (1-3): ").strip()

        if choice == "1":
            person = edit_profile(person)
        elif choice == "2":
            person = change_password(person)
        elif choice == "3":
            return person
        else:
            pesan = "Pilihan tidak valid."

            print("\nYou have entered the number incorrectly.")
            retry = str(input("Try Again? (y/n): ")).strip().lower()
            if retry == "y" or retry == "yes":
                continue

def user_profile(user):
    '''Manage user profile, allowing them to view and edit their information.'''
    return profile_menu(user, "Settings", "Kembali ke Menu")


def admin_profile(admin):
    '''Manage admin profile, allowing them to view and edit their information.'''
    return profile_menu(admin, "Profil Admin", "Kembali ke Navbar Admin")


def edit_profile(person):
    screen("Edit Profil", "Kosongkan jika tidak ingin mengubah")
    fullname = ask("Nama baru") or person['fullname']
    username = ask("Username baru") or person['username']
    email = ask("Email baru") or person['email']
    success, msg = update_profile_query(person['id'], fullname, username, email)
    (show_success if success else show_error)(msg)
    pause()
    if success:
        ok, updated = get_user_by_id(person['id'])
        if ok:
            return updated
    return person


def change_password(person):
    screen("Ganti Password", f"Minimal {MIN_PASSWORD} karakter")
    old_password = input_password(f"{'Password lama'.ljust(18)}: ").strip()
    new_password = input_password(f"{'Password baru'.ljust(18)}: ").strip()
    valid, msg_valid = password_validation(new_password)
    if not valid:
        show_error(msg_valid)
        pause()
        return person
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
        screen("Mulai Chat")
        show_error("API key belum diatur. Isi API_KEY di file .env.")
        pause()
        return
    while True:
        screen("Mulai Chat", "Ceritakan aktivitasmu, CatatBot yang mencatat.")
        show_info("Apa yang ingin / sudah kamu lakukan hari ini dan besok?")
        user_input = ask("Kamu")
        show_info("Berapa lama kamu mengerjakannya? (contoh: 1 jam 30 menit)")
        duration_input = ask("Durasi")
        obj = {
            "contents": [{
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
                print()
                card("CatatBot", [answer], bullet="")
                history_success, history_msg = chat_activity_query(user['id'], user_input, duration_input)
                if not history_success:
                    show_error(f"Gagal mencatat aktivitas: {history_msg}")
                else:
                    log_chat_history(history_msg)
                    show_success("Aktivitasmu sudah dicatat! +10 XP")
            else:
                show_error("Maaf, CatatBot belum bisa membalas. Coba lagi.")
                if confirm("Coba lagi?"):
                    continue
            if confirm("Catat aktivitas lagi?"):
                continue
            break
        elif res.status_code == 429:
            show_error("Batas penggunaan API tercapai. Tunggu sebentar lalu coba lagi.")
            pause()
            break
        else:
            show_error(f"Gagal menghubungi API. Status code: {res.status_code}")
            pause()
            break

            print(f"\nCatatBot: Failed to get response from API. Status code: {res.status_code}")
            print(res.text)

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
    ok_u, users = get_all_users_rankings()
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

# Authentication 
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

# ============================================================
# User: History Activities
# ============================================================
def history_activities(user):
    pesan = ""
    while True:
        ok, activities = get_user_activities(user['id'])
        if not ok:
            show_error(f"Gagal memuat aktivitas: {activities}")
            pause()
            return
        screen("Riwayat Aktivitas", "Semua catatan yang pernah kamu buat")
        rows = [[str(i), a['description'], a['duration'], str(a['created_at'])[:16]]
                for i, a in enumerate(activities, start=1)]
        table(["No", "Deskripsi", "Durasi", "Waktu Dicatat"], rows, [3, 30, 14, 16])
        if pesan:
            show_error(pesan)
            pesan = ""
        pilihan = input("\nNomor untuk lihat detail (Enter untuk kembali): ").strip()
        if pilihan == "":
            return
        if pilihan.isdigit() and 1 <= int(pilihan) <= len(activities):
            detail_activity(activities[int(pilihan) - 1]['id'])
        else:
            pesan = "Nomor aktivitas tidak valid."


def detail_activity(activity_id):
    ok, activity = get_activity_by_id(activity_id)
    if not ok:
        show_error(f"Gagal memuat detail: {activity}")
        pause()
        return
    screen("Detail Aktivitas")
    card("Catatan", [
        f"Deskripsi : {activity['description']}",
        f"Durasi    : {activity['duration']}",
        f"Dicatat   : {activity['created_at']}",
    ], bullet="")
    pause("Tekan Enter untuk kembali...")


# ============================================================
# User: Rankings
# ============================================================
def rankings(user):
    ok_u, users = get_all_users_rankings()
    ok_a, activities = get_all_activities()
    if not ok_u or not ok_a:
        show_error("Gagal memuat data ranking.")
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

    screen("Sistem Ranking", "Setiap catatan membawamu selangkah lebih maju.")
    stat_cards([("PERINGKAT SAYA", f"#{my_pos}" if my_pos else "-"),
                ("TOTAL XP", f"{my_xp} XP"), ("LEVEL", get_level(my_xp))])

    berikutnya = [(m, n) for m, n in LEVELS if m > my_xp]
    if berikutnya:
        target_xp, target_name = berikutnya[-1]
        print(f"\nMenuju {target_name}  {progress_bar(my_xp, target_xp)}  {my_xp}/{target_xp} XP")
    else:
        print("\nLevel maksimum tercapai!")

def baris(rank, uid):
    xp = notes[uid] * 10
    nama = names[uid] + (" (Kamu)" if uid == my_id else "")
    return [str(rank), nama, str(notes[uid]), f"{xp} XP", get_level(xp)]

rows = [baris(i, uid) for i, uid in enumerate(urutan[:10], start=1)]
if my_pos and my_pos > 10:
    rows.append(baris(my_pos, my_id))
        
# User Registration
def register():
    fullname = input("Input your name            : ").strip()
    username = input("Input your username        : ").strip()
    email    = input("Input your email address   : ").strip()

    print("\nPapan Peringkat")
    table(["Rank", "Pengguna", "Catatan", "XP", "Level"], rows, [4, 20, 8, 10, 8])
    print()
    card("Kumpulkan lebih banyak poin", ["Buat catatan baru  +10 XP"])
    pause("Tekan Enter untuk kembali...")


# ============================================================
# User: Notification History
# ============================================================
def notification_history(user):
    user_id = user['id']
    page = 1
    f = {"keyword": "", "category": None, "status": None, "date_from": None, "date_to": None}
    pesan = ""

    while True:
        _, total_received = count_user_notifications_query(user_id)
        ok, result = get_user_notifications_query(
            user_id, f["keyword"], f["category"], f["status"],
            f["date_from"], f["date_to"], PER_PAGE, (page - 1) * PER_PAGE
        )
        if not ok:
            show_error(result)
            pause()
            return
        rows_db, total = result
        total_pages = max(1, -(-total // PER_PAGE))
        if page > total_pages:
            page = total_pages
            continue

        screen("Riwayat Notifikasi", "Pantau riwayat notifikasi yang kamu dapatkan")
        stat_cards([("TOTAL NOTIFIKASI", total_received)])
        print()
        show_info(f"Filter: cari={f['keyword'] or '-'} | kategori={f['category'] or 'semua'} | "
                  f"status={f['status'] or 'semua'}")
        show_info(f"Tanggal: {f['date_from'] or '...'} s/d {f['date_to'] or '...'}")
        print()

        rows = []
        for i, n in enumerate(rows_db, start=1):
            nomor = (page - 1) * PER_PAGE + i
            status = "Dibaca" if n['is_read'] else "BARU"
            rows.append([str(nomor), f"{n['title']} - {n['message']}",
                         CATEGORY_LABEL.get(n['category'], n['category']),
                         str(n['created_at'])[:16], status])
        table(["No", "Deskripsi", "Kategori", "Tanggal", "Status"], rows, [3, 24, 13, 16, 7])

        mulai = (page - 1) * PER_PAGE + 1 if total else 0
        akhir = min(page * PER_PAGE, total)
        show_info(f"Menampilkan {mulai}-{akhir} dari {total}  |  Halaman {page}/{total_pages}")
        print()
        print("[N] Next  [P] Prev  [V] Detail  [S] Cari  [C] Kategori")
        print("[T] Status  [D] Tanggal  [R] Reset  [B] Kembali")
        if pesan:
            show_error(pesan)
            pesan = ""
        choice = input("\nPilih: ").strip().lower()

        if choice == "n":
            if page < total_pages:
                page += 1
            else:
                pesan = "Sudah di halaman terakhir."
        elif choice == "p":
            if page > 1:
                page -= 1
            else:
                pesan = "Sudah di halaman pertama."
        elif choice == "v":
            nomor = ask("Nomor notifikasi")
            idx = int(nomor) - (page - 1) * PER_PAGE if nomor.isdigit() else 0
            if 1 <= idx <= len(rows_db):
                notification_detail(rows_db[idx - 1]['id'], user_id)
            else:
                pesan = "Nomor tidak ada di halaman ini."
        elif choice == "s":
            f["keyword"] = ask("Kata kunci")
            page = 1
        elif choice == "c":
            sel = ask("1=Pemberitahuan 2=Pengingat, kosong=semua", 0)
            f["category"] = {"1": "announcement", "2": "reminder"}.get(sel)
            page = 1
        elif choice == "t":
            sel = ask("1=Dibaca 2=Belum dibaca, kosong=semua", 0)
            f["status"] = {"1": "read", "2": "unread"}.get(sel)
            page = 1
        elif choice == "d":
            f["date_from"] = ask("Dari (YYYY-MM-DD)") or None
            f["date_to"] = ask("Sampai (YYYY-MM-DD)") or None
            page = 1
        elif choice == "r":
            f = {"keyword": "", "category": None, "status": None, "date_from": None, "date_to": None}
            page = 1
        elif choice == "b":
            return
        else:
            pesan = "Pilihan tidak valid."


def notification_detail(notification_id, user_id):
    ok, n = get_notification_detail_query(notification_id, user_id)
    if not ok:
        show_error(n)
        pause()
        return
    screen("Detail Notifikasi")
    card(n['title'], [
        f"Kategori : {CATEGORY_LABEL.get(n['category'], n['category'])}",
        f"Tanggal  : {n['created_at']}",
    ], bullet="")
    print()
    card("Pesan", [n['message']], bullet="")
    pause("Tekan Enter untuk kembali...")

def _row_val(row, key, default=None):
    try:
        val = row[key]
        return default if val is None else val
    except (KeyError, IndexError, TypeError):
        return default


# ============================================================
# Admin: Beranda (Konten Utama & Akses Cepat)
# ============================================================
def beranda_admin(admin):
    pesan = ""
    while True:
        ok_stats, stats = get_notification_stats_query()
        total_users = stats['total_users'] if ok_stats else 0
        active_users = stats['active_users'] if ok_stats else 0

        ok_act, all_activities = get_all_activities()
        all_activities = list(all_activities) if ok_act and all_activities else []
        total_aktivitas = len(all_activities)

        ok_u, all_users = get_all_users_query()
        user_map = {
            _row_val(u, 'id'): _row_val(u, 'fullname', f"User #{_row_val(u, 'id')}")
            for u in (all_users or [])
        } if ok_u else {}

        slot_jam = {
            "06.00": 0, "09.00": 0, "12.00": 0,
            "15.00": 0, "18.00": 0, "21.00": 0, "00.00": 0
        }
        for a in all_activities:
            waktu_str = str(_row_val(a, 'created_at', ''))
            if len(waktu_str) >= 13 and waktu_str[11:13].isdigit():
                jam = int(waktu_str[11:13])
                if 5 <= jam < 8:
                    slot_jam["06.00"] += 1
                elif 8 <= jam < 11:
                    slot_jam["09.00"] += 1
                elif 11 <= jam < 14:
                    slot_jam["12.00"] += 1
                elif 14 <= jam < 17:
                    slot_jam["15.00"] += 1
                elif 17 <= jam < 20:
                    slot_jam["18.00"] += 1
                elif 20 <= jam < 23:
                    slot_jam["21.00"] += 1
                else:
                    slot_jam["00.00"] += 1

        screen(f"Halo, {_row_val(admin, 'fullname', 'Admin')}!", "Kelola pengguna dan pantau aktivitas CatatBot.")

        stat_cards([
            ("TOTAL USER", f"{total_users} akun"),
            ("USER AKTIF", f"{active_users}/{total_users}"),
            ("TOTAL AKTIVITAS", total_aktivitas),
        ], w=20)

        print("\n[ Aktivitas Pengguna Berdasarkan Jam ]")
        max_val = max(slot_jam.values()) if any(slot_jam.values()) else 1
        for label_jam, jumlah in slot_jam.items():
            panjang_bar = int((jumlah / max_val) * 24) if max_val > 0 else 0
            bar = "█" * panjang_bar
            print(f"  {label_jam} | {bar:<24} ({jumlah})")

        print("\n[ Aktivitas Terakhir ]")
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
            table(["No", "Pengguna", "Aktivitas", "Waktu"], rows_act, [3, 16, 26, 16])
        else:
            show_info("Belum ada aktivitas tercatat.")

        print("\nAkses Cepat Bagian:")
        menu_item("1", "Manajemen User (Kelola User)", "Lihat, edit, atau hapus akun pengguna")
        menu_item("2", "Kelola Notifikasi", "Kirim pengumuman atau pengingat ke user")
        menu_item("3", "Lihat Semua Aktivitas", "Tampilkan seluruh log aktivitas pengguna")
        menu_item("0", "Kembali ke Navbar Admin", "Kembali ke menu navigasi utama admin")

        if pesan:
            show_error(pesan)
            pesan = ""

        choice = input("\nPilih bagian (0-3): ").strip()

        if choice == "1":
            manage_user_data_page(_row_val(admin, 'id'))
        elif choice == "2":
            manage_notifications_page(_row_val(admin, 'id'))
        elif choice == "3":
            all_activities_admin_view(all_activities, user_map)
        elif choice == "0":
            return
        else:
            pesan = "Pilihan tidak valid. Masukkan angka 0-3."


def all_activities_admin_view(all_activities, user_map):
    '''Halaman detail untuk melihat seluruh aktivitas pengguna (pintasan "Lihat Semua").'''
    screen("Semua Aktivitas Pengguna", "Seluruh catatan aktivitas yang masuk di CatatBot")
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
        table(["No", "Pengguna", "Deskripsi", "Durasi", "Waktu"], rows, [3, 15, 24, 10, 16])
    else:
        show_info("Belum ada aktivitas tercatat.")
    pause("Tekan Enter untuk kembali ke Beranda Admin...")
    
# ============================================================
# Admin: Dashboard / Navbar Utama Admin
# ============================================================
# Admin dashboard and profile management functions
def dashboard(admin):
    pesan = ""
    while True:
        screen("Panel Admin", f"Halo, {admin['fullname']} (Administrator)")
        menu_item("1", "Beranda", "Ringkasan statistik, grafik jam, & aktivitas terbaru")
        menu_item("2", "Kelola User", "Lihat, ubah, dan hapus akun pengguna")
        menu_item("3", "Kelola Notifikasi", "Kirim pengumuman dan pengingat")
        menu_item("4", "Settings", "Profil dan password admin")
        menu_item("5", "Logout", "Keluar dari dashboard")
        if pesan:
            show_error(pesan)
            pesan = ""
        choice = input("\nPilih menu (1-5): ").strip()

        if choice == "1":
            beranda_admin(admin)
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
            pesan = "Pilihan tidak valid. Masukkan angka 1-5."


# ============================================================
# Admin: Manage Users
# ============================================================
def manage_user_data_page(admin_id=None):
    pesan = ""
    while True:
        success, users = get_all_users_query()
        if not success:
            show_error(users)
            pause()
            return

        screen("Kelola User", "Kelola data pengguna CatatBot")
        rows = [[str(u['id']), u['fullname'], u['username'], u['role'],
                 u['status'], str(u['total_activities'])] for u in users]
        table(["ID", "Nama", "Username", "Role", "Status", "Catatan"], rows, [4, 16, 14, 7, 9, 7])
        print()
        menu_item("1", "Lihat Detail User")
        menu_item("2", "Edit User")
        menu_item("3", "Hapus User")
        menu_item("4", "Kembali ke Menu Sebelumnya")
        if pesan:
            show_error(pesan)
            pesan = ""
        choice = input("\nPilih menu (1-4): ").strip()

        if choice in ("1", "2", "3"):
            try:
                user_id = int(ask("ID User"))
            except ValueError:
                pesan = "ID user tidak valid."
                continue
            if choice == "1":
                view_user_detail(user_id)
            elif choice == "2":
                edit_user_data(user_id)
            else:
                if admin_id is not None and user_id == admin_id:
                    pesan = "Kamu tidak bisa menghapus akun admin sendiri."
                else:
                    delete_user_data(user_id)
        elif choice == "4":
            return
        else:
            pesan = "Pilihan tidak valid."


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
        f"Status Akun    : {user['status']}",
        f"Total Catatan  : {user['total_activities']}",
        f"Dibuat         : {user['created_at']}",
        f"Diperbarui     : {user['updated_at']}",
    ], bullet="")
    pause("Tekan Enter untuk kembali...")


def pilih_opsi(label, opsi, sekarang):
    print(f"\n{label}:")
    for k, v in opsi.items():
        print(f"  {k}. {v.capitalize()}")
    jawab = ask(f"Pilih [{sekarang}]")
    if jawab == "":
        return sekarang
    return opsi.get(jawab)


def edit_user_data(user_id):
    success, user = get_user_detail_query(user_id)
    if not success:
        show_error(user)
        pause()
        return

    screen("Edit User", "Kosongkan jika tidak ingin mengubah")
    card("Data Saat Ini", [
        f"ID User  : {user['id']} (tidak bisa diubah)",
        f"Nama     : {user['fullname']}",
        f"Username : {user['username']}",
        f"Email    : {user['email']}",
        f"Role     : {user['role']}",
        f"Status   : {user['status']}",
    ], bullet="")
    print()
    fullname = ask("Nama lengkap") or user['fullname']
    username = ask("Username") or user['username']
    email = ask("Email") or user['email']

    role = pilih_opsi("Role", {"1": "user", "2": "admin"}, user['role'])
    if role is None:
        show_error("Role tidak valid.")
        pause()
        return
    status = pilih_opsi("Status", {"1": "active", "2": "inactive"}, user['status'])
    if status is None:
        show_error("Status tidak valid.")
        pause()
        return

    print()
    card("Konfirmasi Perubahan", [
        f"Nama     : {fullname}",
        f"Username : {username}",
        f"Email    : {email}",
        f"Role     : {role}",
        f"Status   : {status}",
    ], bullet="")

    if confirm("Simpan perubahan?"):
        success, message = update_user_admin_query(user_id, fullname, username, email, role, status)
        (show_success if success else show_error)(message)
    else:
        show_info("Perubahan dibatalkan.")
    pause()


def delete_user_data(user_id):
    success, user = get_user_detail_query(user_id)
    if not success:
        show_error(user)
        pause()
        return

    screen("Hapus User", "Tindakan ini tidak bisa dibatalkan")
    card("User yang akan dihapus", [
        f"ID    : {user['id']}",
        f"Nama  : {user['fullname']}",
        f"Email : {user['email']}",
    ], bullet="")

    if confirm("Yakin ingin menghapus user ini?"):
        success, message = delete_user_admin_query(user_id)
        (show_success if success else show_error)(message)
    else:
        show_info("Penghapusan dibatalkan.")
    pause()


# ============================================================
# Admin: Manage Notifications
# ============================================================
def manage_notifications_page(admin_id):
    keyword = ""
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

        screen("Kelola Notifikasi", "Kirim pemberitahuan dan pengingat ke pengguna")
        stat_cards([("TOTAL USER", stats['total_users']), ("USER AKTIF", stats['active_users'])])
        print("\nDaftar Pengguna" + (f"  (cari: {keyword})" if keyword else ""))
        rows = [[str(u['id']), u['fullname'], u['email'], u['status']] for u in users]
        table(["ID", "Pengguna", "Email", "Status"], rows, [4, 18, 28, 9])
        print()
        menu_item("1", "Tambah Notifikasi", "Kirim ke semua user aktif")
        menu_item("2", "Notifikasi Personal", "Kirim ke satu user")
        menu_item("3", "Cari User")
        menu_item("4", "Reset Pencarian")
        menu_item("5", "Kembali ke Menu Sebelumnya")
        if pesan:
            show_error(pesan)
            pesan = ""
        choice = input("\nPilih menu (1-5): ").strip()

        if choice == "1":
            add_notification_form(admin_id)
        elif choice == "2":
            personal_notification_form(admin_id)
        elif choice == "3":
            keyword = ask("Nama/username/email")
        elif choice == "4":
            keyword = ""
        elif choice == "5":
            return
        else:
            pesan = "Pilihan tidak valid."


def compose_notification():
    print("\nKategori:")
    print("  1. Pemberitahuan")
    print("  2. Pengingat")
    cat_choice = ask("Pilih (1/2)")
    if cat_choice == "1":
        category = "announcement"
    elif cat_choice == "2":
        category = "reminder"
    else:
        show_error("Kategori tidak valid.")
        return None

    title = ask("Judul")
    message = ask("Pesan")
    if not title or not message:
        show_error("Judul dan pesan tidak boleh kosong.")
        return None
    return title, message, category


def add_notification_form(admin_id):
    screen("Tambah Notifikasi", "Penerima: semua pengguna aktif")
    data = compose_notification()
    if not data:
        pause()
        return
    title, message, category = data

    if confirm("Kirim notifikasi?"):
        success, msg = send_notification_query(admin_id, title, message, category)
        (show_success if success else show_error)(msg)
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
        show_info("Dibatalkan.")
    pause()

def personal_notification_form(admin_id):
    screen("Notifikasi Personal", "Kirim notifikasi ke satu pengguna")
    try:
        user_id = int(ask("ID User"))
    except ValueError:
        show_error("ID user tidak valid.")
        pause()
        return
def delete_user_data(user_id):
    success, user = get_user_detail_query(user_id)

    ok, users = search_users_for_notification_query("")
    target = None
    if ok:
        for u in users:
            if u['id'] == user_id:
                target = u
                break
    if not target:
        show_error("User tidak ditemukan.")
        pause()
        return

    print()
    card("Penerima", [f"Nama  : {target['fullname']}", f"Email : {target['email']}"], bullet="")

    data = compose_notification()
    if not data:
        pause()
        return
    title, message, category = data

    if confirm("Kirim notifikasi?"):
        success, msg = send_notification_query(admin_id, title, message, category, user_id=user_id)
        (show_success if success else show_error)(msg)
    else:
        show_info("Dibatalkan.")
    pause()
        print("\nDelete cancelled.")
