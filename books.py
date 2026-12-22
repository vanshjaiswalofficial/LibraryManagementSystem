
from db_config import get_connection


def display_books(books):
    for book in books:
        print("--------------------------------")
        print("Book ID:", book[0])
        print("Title:", book[1])
        print("Author:", book[2])
        print("Category:", book[3])
        print("Total Copies:", book[4])
        print("Available Copies:", book[5])


def add_book():
    connection = get_connection()

    if connection is None:
        return

    cursor = None

    try:
        title = input("Enter Book Title: ").strip()
        author = input("Enter Author Name: ").strip()
        category = input("Enter Book Category: ").strip()
        quantity = int(input("Enter Total Copies: "))

        if not title or not author:
            print("Book title and author name cannot be empty.")
            return

        if quantity <= 0:
            print("Quantity must be greater than zero.")
            return

        cursor = connection.cursor()

        query = """
        INSERT INTO books
        (title, author, category, total_copies, available_copies)
        VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            title,
            author,
            category if category else None,
            quantity,
            quantity
        )

        cursor.execute(query, values)
        connection.commit()

        print("\nBook Added Successfully!")
        print("Generated Book ID:", cursor.lastrowid)

    except ValueError:
        print("Please enter a valid numeric quantity.")

    except Exception as error:
        connection.rollback()
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        connection.close()


def view_books():
    connection = get_connection()

    if connection is None:
        return

    cursor = None

    try:
        cursor = connection.cursor()

        query = "SELECT * FROM books ORDER BY book_id"
        cursor.execute(query)

        books = cursor.fetchall()

        if not books:
            print("\nNo Books Found!")
            return

        print("\n========== BOOK LIST ==========")
        display_books(books)
        print("--------------------------------")

    except Exception as error:
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        connection.close()


def search_book():
    connection = get_connection()

    if connection is None:
        return

    cursor = None

    try:
        cursor = connection.cursor()

        print("\n===== SEARCH BOOK =====")
        print("1. Search by Book ID")
        print("2. Search by Title")
        print("3. Search by Author")
        print("4. Search by Category")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            book_id = int(input("Enter Book ID: "))

            if book_id <= 0:
                print("Book ID must be greater than zero.")
                return

            query = "SELECT * FROM books WHERE book_id = %s"
            cursor.execute(query, (book_id,))

        elif choice == "2":
            title = input("Enter Book Title: ").strip()

            if not title:
                print("Title cannot be empty.")
                return

            query = "SELECT * FROM books WHERE title LIKE %s"
            cursor.execute(query, ('%' + title + '%',))

        elif choice == "3":
            author = input("Enter Author Name: ").strip()

            if not author:
                print("Author name cannot be empty.")
                return

            query = "SELECT * FROM books WHERE author LIKE %s"
            cursor.execute(query, ('%' + author + '%',))

        elif choice == "4":
            category = input("Enter Category: ").strip()

            if not category:
                print("Category cannot be empty.")
                return

            query = "SELECT * FROM books WHERE category LIKE %s"
            cursor.execute(query, ('%' + category + '%',))

        else:
            print("Invalid Choice!")
            return

        results = cursor.fetchall()

        if results:
            print("\n===== SEARCH RESULTS =====")
            display_books(results)
            print("--------------------------------")
        else:
            print("\nNo Book Found!")

    except ValueError:
        print("Please enter a valid numeric Book ID.")

    except Exception as error:
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        connection.close()


def update_book():
    connection = get_connection()

    if connection is None:
        return

    cursor = None

    try:
        cursor = connection.cursor()

        book_id = int(input("Enter Book ID to Update: "))

        if book_id <= 0:
            print("Book ID must be greater than zero.")
            return

        # Lock the selected book during update
        cursor.execute(
            "SELECT * FROM books WHERE book_id = %s FOR UPDATE",
            (book_id,)
        )

        book = cursor.fetchone()

        if book is None:
            print("Book Not Found!")
            return

        print("\nCurrent Book Details:")
        print("Title:", book[1])
        print("Author:", book[2])
        print("Category:", book[3])
        print("Total Copies:", book[4])
        print("Available Copies:", book[5])

        print("\nLeave a field blank to keep its current value.")

        title = input("Enter New Title: ").strip()
        author = input("Enter New Author: ").strip()
        category = input("Enter New Category: ").strip()
        quantity_input = input("Enter New Total Copies: ").strip()

        # Keep old values if input is blank
        if not title:
            title = book[1]

        if not author:
            author = book[2]

        if not category:
            category = book[3]

        if quantity_input:
            quantity = int(quantity_input)
        else:
            quantity = book[4]

        if quantity <= 0:
            print("Quantity must be greater than zero.")
            return

        issued_copies = book[4] - book[5]

        if quantity < issued_copies:
            print("Quantity cannot be less than issued copies.")
            return

        available = quantity - issued_copies

        query = """
        UPDATE books
        SET title = %s,
            author = %s,
            category = %s,
            total_copies = %s,
            available_copies = %s
        WHERE book_id = %s
        """

        values = (
            title,
            author,
            category,
            quantity,
            available,
            book_id
        )

        cursor.execute(query, values)
        connection.commit()

        print("\nBook Updated Successfully!")

    except ValueError:
        connection.rollback()
        print("Please enter valid numeric values.")

    except Exception as error:
        connection.rollback()
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        connection.close()


def delete_book():
    connection = get_connection()

    if connection is None:
        return

    cursor = None

    try:
        cursor = connection.cursor()

        book_id = int(input("Enter Book ID to Delete: "))

        if book_id <= 0:
            print("Book ID must be greater than zero.")
            return

        # Lock the selected book during deletion
        cursor.execute(
            "SELECT * FROM books WHERE book_id = %s FOR UPDATE",
            (book_id,)
        )

        book = cursor.fetchone()

        if book is None:
            print("Book Not Found!")
            return

        print("\nBook Details:")
        print("Book ID:", book[0])
        print("Title:", book[1])
        print("Author:", book[2])

        cursor.execute(
            "SELECT COUNT(*) FROM transactions WHERE book_id = %s",
            (book_id,)
        )

        transaction_count = cursor.fetchone()[0]

        if transaction_count > 0:
            print("\nCannot Delete!")
            print("This book has transaction history.")
            return

        confirm = input(
            "\nAre you sure you want to delete? (y/n): "
        ).strip().lower()

        if confirm == "y":

            cursor.execute(
                "DELETE FROM books WHERE book_id = %s",
                (book_id,)
            )

            connection.commit()

            print("\nBook Deleted Successfully!")

        else:
            print("Delete Cancelled.")

    except ValueError:
        print("Please enter a valid Book ID.")

    except Exception as error:
        connection.rollback()
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        connection.close()
