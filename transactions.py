
from db_config import get_connection


# 1. ISSUE BOOK
def issue_book():
    connection = get_connection()

    if connection is None:
        return

    try:
        cursor = connection.cursor()

        print("\n===== ISSUE BOOK =====")

        book_id = input("Enter Book ID: ")
        member_id = input("Enter Member ID: ")

        # Check book availability and lock its row
        cursor.execute(
            "SELECT * FROM books WHERE book_id = %s FOR UPDATE",
            (book_id,)
        )

        book = cursor.fetchone()

        if book is None:
            print("\nBook Not Found!")
            connection.rollback()
            return

        if book[5] <= 0:
            print("\nBook is Currently Not Available!")
            connection.rollback()
            return

        # Check member
        cursor.execute(
            "SELECT * FROM members WHERE member_id = %s",
            (member_id,)
        )

        member = cursor.fetchone()

        if member is None:
            print("\nMember Not Found!")
            connection.rollback()
            return

        # Create transaction
        query = """
        INSERT INTO transactions
        (book_id, member_id, issue_date, due_date)
        VALUES (%s, %s, CURDATE(),
                DATE_ADD(CURDATE(), INTERVAL 14 DAY))
        """

        cursor.execute(query, (book_id, member_id))

        transaction_id = cursor.lastrowid

        # Reduce available copies
        cursor.execute(
            """
            UPDATE books
            SET available_copies = available_copies - 1
            WHERE book_id = %s AND available_copies > 0
            """,
            (book_id,)
        )

        if cursor.rowcount != 1:
            connection.rollback()
            print("\nBook is Currently Not Available!")
            return

        connection.commit()

        print("\nBook Issued Successfully!")
        print("Transaction ID:", transaction_id)
        print("Book Name:", book[1])
        print("Member Name:", member[1])
        print("Return Within: 14 Days")

    except Exception as error:
        connection.rollback()
        print("Error:", error)

    finally:
        if 'cursor' in locals():
            cursor.close()

        connection.close()


# 2. RETURN BOOK
def return_book():
    connection = get_connection()

    if connection is None:
        return

    try:
        cursor = connection.cursor()

        print("\n===== RETURN BOOK =====")

        transaction_id = input("Enter Transaction ID: ")

        query = """
        SELECT t.transaction_id, t.book_id, t.due_date,
               t.status, b.title
        FROM transactions t
        JOIN books b ON t.book_id = b.book_id
        WHERE t.transaction_id = %s
        FOR UPDATE
        """

        cursor.execute(query, (transaction_id,))
        transaction = cursor.fetchone()

        if transaction is None:
            print("\nTransaction Not Found!")
            connection.rollback()
            return

        if transaction[3] == "RETURNED":
            print("\nThis Book Has Already Been Returned!")
            connection.rollback()
            return

        # Calculate fine: Rs. 5 per overdue day
        cursor.execute(
            """
            SELECT GREATEST(
                DATEDIFF(CURDATE(), %s), 0
            ) * 5
            """,
            (transaction[2],)
        )

        fine = cursor.fetchone()[0]

        # Update transaction
        cursor.execute(
            """
            UPDATE transactions
            SET return_date = CURDATE(),
                fine_amount = %s,
                status = 'RETURNED'
            WHERE transaction_id = %s
            """,
            (fine, transaction_id)
        )

        # Increase available copies
        cursor.execute(
            """
            UPDATE books
            SET available_copies = available_copies + 1
            WHERE book_id = %s
            """,
            (transaction[1],)
        )

        connection.commit()

        print("\nBook Returned Successfully!")
        print("Book Name:", transaction[4])
        print("Fine Amount: Rs.", fine)

        if fine > 0:
            print("Please Pay the Fine.")
        else:
            print("No Fine! Book Returned On Time.")

    except Exception as error:
        connection.rollback()
        print("Error:", error)

    finally:
        if 'cursor' in locals():
            cursor.close()

        connection.close()


# 3. VIEW ALL TRANSACTIONS
def view_transactions():
    connection = get_connection()

    if connection is None:
        return

    try:
        cursor = connection.cursor()

        query = """
        SELECT
            t.transaction_id,
            b.title,
            m.name,
            t.issue_date,
            t.due_date,
            t.return_date,
            t.fine_amount,
            t.status
        FROM transactions t
        JOIN books b ON t.book_id = b.book_id
        JOIN members m ON t.member_id = m.member_id
        ORDER BY t.transaction_id DESC
        """

        cursor.execute(query)
        transactions = cursor.fetchall()

        if not transactions:
            print("\nNo Transactions Found!")

        else:
            print("\n========== ALL TRANSACTIONS ==========")

            for transaction in transactions:
                print("\n--------------------------------------")
                print("Transaction ID:", transaction[0])
                print("Book Name:", transaction[1])
                print("Member Name:", transaction[2])
                print("Issue Date:", transaction[3])
                print("Due Date:", transaction[4])
                print(
                    "Return Date:",
                    transaction[5] if transaction[5] else "Not Returned"
                )
                print("Fine Amount: Rs.", transaction[6])
                print("Status:", transaction[7])

    except Exception as error:
        print("Error:", error)

    finally:
        if 'cursor' in locals():
            cursor.close()

        connection.close()


# 4. VIEW CURRENTLY ISSUED BOOKS
def view_issued_books():
    connection = get_connection()

    if connection is None:
        return

    try:
        cursor = connection.cursor()

        query = """
        SELECT
            t.transaction_id,
            b.title,
            m.name,
            t.issue_date,
            t.due_date
        FROM transactions t
        JOIN books b ON t.book_id = b.book_id
        JOIN members m ON t.member_id = m.member_id
        WHERE t.status = 'ISSUED'
        ORDER BY t.due_date
        """

        cursor.execute(query)
        records = cursor.fetchall()

        if not records:
            print("\nNo Currently Issued Books!")

        else:
            print("\n===== CURRENTLY ISSUED BOOKS =====")

            for record in records:
                print("\n--------------------------------")
                print("Transaction ID:", record[0])
                print("Book Name:", record[1])
                print("Member Name:", record[2])
                print("Issue Date:", record[3])
                print("Due Date:", record[4])

    except Exception as error:
        print("Error:", error)

    finally:
        if 'cursor' in locals():
            cursor.close()

        connection.close()


# 5. VIEW OVERDUE BOOKS
def view_overdue_books():
    connection = get_connection()

    if connection is None:
        return

    try:
        cursor = connection.cursor()

        query = """
        SELECT
            t.transaction_id,
            b.title,
            m.name,
            m.phone,
            t.issue_date,
            t.due_date,
            DATEDIFF(CURDATE(), t.due_date) AS overdue_days,
            DATEDIFF(CURDATE(), t.due_date) * 5 AS fine
        FROM transactions t
        JOIN books b ON t.book_id = b.book_id
        JOIN members m ON t.member_id = m.member_id
        WHERE t.status = 'ISSUED'
        AND t.due_date < CURDATE()
        ORDER BY t.due_date
        """

        cursor.execute(query)
        records = cursor.fetchall()

        if not records:
            print("\nNo Overdue Books Found!")

        else:
            print("\n========== OVERDUE BOOKS ==========")

            for record in records:
                print("\n--------------------------------")
                print("Transaction ID:", record[0])
                print("Book Name:", record[1])
                print("Member Name:", record[2])
                print("Phone:", record[3])
                print("Issue Date:", record[4])
                print("Due Date:", record[5])
                print("Overdue Days:", record[6])
                print("Current Fine: Rs.", record[7])

    except Exception as error:
        print("Error:", error)

    finally:
        if 'cursor' in locals():
            cursor.close()

        connection.close()


# 6. LIBRARY DASHBOARD
def library_dashboard():
    connection = get_connection()

    if connection is None:
        return

    try:
        cursor = connection.cursor()

        # Total Book Titles
        cursor.execute("SELECT COUNT(*) FROM books")
        total_titles = cursor.fetchone()[0]

        # Total Book Copies
        cursor.execute("SELECT SUM(total_copies) FROM books")
        total_copies = cursor.fetchone()[0] or 0

        # Available Book Copies
        cursor.execute("SELECT SUM(available_copies) FROM books")
        available_books = cursor.fetchone()[0] or 0

        # Total Registered Members
        cursor.execute("SELECT COUNT(*) FROM members")
        total_members = cursor.fetchone()[0]

        # Currently Issued Books
        cursor.execute(
            "SELECT COUNT(*) FROM transactions WHERE status = 'ISSUED'"
        )
        issued_books = cursor.fetchone()[0]

        # Returned Books
        cursor.execute(
            "SELECT COUNT(*) FROM transactions WHERE status = 'RETURNED'"
        )
        returned_books = cursor.fetchone()[0]

        # Overdue Books
        cursor.execute("""
            SELECT COUNT(*)
            FROM transactions
            WHERE status = 'ISSUED'
            AND due_date < CURDATE()
        """)
        overdue_books = cursor.fetchone()[0]

        # Total Fine Collected
        cursor.execute(
            """
            SELECT SUM(fine_amount)
            FROM transactions
            WHERE status = 'RETURNED'
            """
        )
        total_fine = cursor.fetchone()[0] or 0

        print("\n======================================")
        print("       LIBRARY MANAGEMENT DASHBOARD")
        print("======================================")

        print("\nBOOK INFORMATION")
        print("--------------------------------------")
        print("Total Book Titles:", total_titles)
        print("Total Book Copies:", total_copies)
        print("Available Book Copies:", available_books)

        print("\nMEMBER INFORMATION")
        print("--------------------------------------")
        print("Total Registered Members:", total_members)

        print("\nTRANSACTION INFORMATION")
        print("--------------------------------------")
        print("Currently Issued Books:", issued_books)
        print("Returned Books:", returned_books)
        print("Overdue Books:", overdue_books)

        print("\nFINE INFORMATION")
        print("--------------------------------------")
        print("Total Fine Collected: Rs.", total_fine)

        print("\n======================================")

    except Exception as error:
        print("Error:", error)

    finally:
        if 'cursor' in locals():
            cursor.close()

        connection.close()
