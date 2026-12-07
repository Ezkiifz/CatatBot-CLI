import sys
from function import register, login

# Main application loop
if __name__ == "__main__":
    while True:
        print("\n================================")
        print("    Welcome to CatatBot CLI!    ")
        print("================================")
        print("1. Login   ")
        print("2. Register")
        print("3. Exit    ")
        choice_list = int(input("Input (1/2/3): ").strip())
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

