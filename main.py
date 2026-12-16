import sys
from auth import (
    register, login
)
from ui import (
    clear_screen, banner, header, card, menu_item, divider, show_error, show_info, pause
)

def tampilkan_menu_utama():
    clear_screen()
    banner()
    print("One place for all your notes.")
    print("Save activities, reach targets, and level up.")
    print()
    card("big ideas, small steps.", [
        "Log your daily activities",
        "View your history and statistics",
        "Climb the leaderboard and level up",
    ])
    print()
    divider()
    print("Main Menu")
    print()
    menu_item("1", "Login", "Sign in to your account")
    menu_item("2", "Register", "Create New Account")
    menu_item("3", "Exit", "Exit the application")
    divider()
    
# Main application loop
if __name__ == "__main__":
    pesan_error = ""
    while True:
        tampilkan_menu_utama()
        if pesan_error:
            show_error(pesan_error)
            pesan_error = ""
        choice = input("\n  Choose menu (1/2/3): ").strip()

        if choice == "1":
            login()
            pause("Press Enter to return to main menu...")
        elif choice == "2":
            register()
            pause("Press Enter to return to main menu...")
        elif choice == "3":
            print()
            show_info("Thank you for using CatatBot. Goodbye!")
            sys.exit()
        else:
            pesan_error = "Invalid choice. Enter 1, 2, or 3."
