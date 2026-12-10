import sys
from function import register, login
from ui import (clear_screen, banner, header, card, menu_item, divider,
                paint, show_error, show_info, pause)


def tampilkan_menu_utama():
    clear_screen()
    banner()
    print("Satu tempat untuk semua catatanmu.")
    print("Simpan aktivitas, capai target, dan raih levelmu.")
    print()
    card("Ide besar, langkah kecil.", [
        "Catat aktivitas harianmu",
        "Lihat riwayat dan statistikmu",
        "Raih peringkat dan naik level",
    ])
    print()
    divider()
    print("MENU UTAMA")
    print()
    menu_item("1", "Login", "Masuk ke akunmu")
    menu_item("2", "Register", "Buat akun baru")
    menu_item("3", "Exit", "Keluar dari aplikasi")
    divider()
    
# Main application loop
if __name__ == "__main__":
    pesan_error = ""
    while True:
        tampilkan_menu_utama()
        if pesan_error:
            show_error(pesan_error)
            pesan_error = ""
        choice = input("\n  Pilih menu (1/2/3): ").strip()

        if choice == "1":
            login()
            pause("Tekan Enter untuk kembali ke menu utama...")
        elif choice == "2":
            register()
            pause("Tekan Enter untuk kembali ke menu utama...")
        elif choice == "3":
            print()
            show_info("Terima kasih sudah memakai CatatBot. Sampai jumpa!")
            sys.exit()
        else:
            pesan_error = "Pilihan tidak valid. Masukkan angka 1, 2, atau 3."
