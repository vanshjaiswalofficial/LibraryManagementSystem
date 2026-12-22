from books import add_book, view_books, search_book, update_book, delete_book
from members import add_member, view_members, search_member, update_member, delete_member

from transactions import (
    issue_book,
    return_book,
    view_transactions,
    view_issued_books,
    view_overdue_books,
    library_dashboard
)
while True:
    print("\n===== LIBRARY MANAGEMENT SYSTEM =====")

    print("1. Add Book")
    print("2. View Books")
    print("3. Search Book")
    print("4. Update Book")
    print("5. Delete Book")

    print("6. Register Member")
    print("7. View Members")
    print("8. Search Member")
    print("9. Update Member")
    print("10. Delete Member")

    print("11. Issue Book")
    print("12. Return Book")
    print("13. View All Transactions")
    print("14. View Currently Issued Books")
    print("15. View Overdue Books")

    print("16. Library Dashboard")
    print("17. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        add_book()

    elif choice == "2":
        view_books()

    elif choice == "3":
        search_book()

    elif choice == "4":
        update_book()

    elif choice == "5":
        delete_book()

    elif choice == "6":
        add_member()    

    elif choice == "7":
        view_members()   

    elif choice == "8":
        search_member()

    elif choice == "9":
        update_member()

    elif choice == "10":
        delete_member()

    elif choice == "11":
        issue_book()

    elif choice == "12":
        return_book()

    elif choice == "13":
        view_transactions()

    elif choice == "14":
        view_issued_books()

    elif choice == "15":
        view_overdue_books()

    elif choice == "16":
        library_dashboard()

    elif choice == "17":
        print("Thank you for using Library Management System!")
        break

    else:
        print("Invalid Choice! Please Try Again.")

    