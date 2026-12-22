
from db_config import get_connection


def display_members(members):
    for member in members:
        print("--------------------------------")
        print("Member ID:", member[0])
        print("Name:", member[1])
        print("Email:", member[2])
        print("Phone:", member[3])


def add_member():
    connection = get_connection()

    if connection is None:
        return

    cursor = None

    try:
        name = input("Enter Member Name: ").strip()
        email = input("Enter Email: ").strip()
        phone = input("Enter Phone Number: ").strip()

        if not name:
            print("Name cannot be empty!")
            return

        cursor = connection.cursor()

        query = """
        INSERT INTO members (name, email, phone)
        VALUES (%s, %s, %s)
        """

        values = (
            name,
            email if email else None,
            phone if phone else None
        )

        cursor.execute(query, values)
        connection.commit()

        print("\nMember Registered Successfully!")
        print("Member ID:", cursor.lastrowid)

    except Exception as error:
        connection.rollback()
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        connection.close()


def view_members():
    connection = get_connection()

    if connection is None:
        return

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM members ORDER BY member_id"
        )

        members = cursor.fetchall()

        if not members:
            print("\nNo Members Found!")
            return

        print("\n===== REGISTERED MEMBERS =====")
        display_members(members)
        print("--------------------------------")

    except Exception as error:
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        connection.close()


def search_member():
    connection = get_connection()

    if connection is None:
        return

    cursor = None

    try:
        cursor = connection.cursor()

        print("\n===== SEARCH MEMBER =====")
        print("1. Search by Member ID")
        print("2. Search by Name")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            member_id = int(input("Enter Member ID: "))

            if member_id <= 0:
                print("Member ID must be greater than zero.")
                return

            query = """
            SELECT * FROM members
            WHERE member_id = %s
            """

            cursor.execute(query, (member_id,))

        elif choice == "2":
            name = input("Enter Member Name: ").strip()

            if not name:
                print("Name cannot be empty.")
                return

            query = """
            SELECT * FROM members
            WHERE name LIKE %s
            """

            cursor.execute(query, ("%" + name + "%",))

        else:
            print("Invalid Choice!")
            return

        members = cursor.fetchall()

        if not members:
            print("\nNo Member Found!")
        else:
            print("\n===== SEARCH RESULTS =====")
            display_members(members)
            print("--------------------------------")

    except ValueError:
        print("Please enter a valid numeric Member ID.")

    except Exception as error:
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        connection.close()


def update_member():
    connection = get_connection()

    if connection is None:
        return

    cursor = None

    try:
        cursor = connection.cursor()

        member_id = int(input("Enter Member ID to Update: "))

        if member_id <= 0:
            print("Member ID must be greater than zero.")
            return

        cursor.execute(
            "SELECT * FROM members WHERE member_id = %s FOR UPDATE",
            (member_id,)
        )

        member = cursor.fetchone()

        if member is None:
            print("\nMember Not Found!")
            return

        print("\nCurrent Member Details:")
        print("Name:", member[1])
        print("Email:", member[2])
        print("Phone:", member[3])

        print("\nLeave a field blank to keep its current value.")

        name = input("Enter New Name: ").strip()
        email = input("Enter New Email: ").strip()
        phone = input("Enter New Phone Number: ").strip()

        if not name:
            name = member[1]

        if not email:
            email = member[2]

        if not phone:
            phone = member[3]

        query = """
        UPDATE members
        SET name = %s,
            email = %s,
            phone = %s
        WHERE member_id = %s
        """

        values = (name, email, phone, member_id)

        cursor.execute(query, values)
        connection.commit()

        print("\nMember Updated Successfully!")

    except ValueError:
        connection.rollback()
        print("Please enter a valid numeric Member ID.")

    except Exception as error:
        connection.rollback()
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        connection.close()


def delete_member():
    connection = get_connection()

    if connection is None:
        return

    cursor = None

    try:
        cursor = connection.cursor()

        member_id = int(input("Enter Member ID to Delete: "))

        if member_id <= 0:
            print("Member ID must be greater than zero.")
            return

        cursor.execute(
            "SELECT * FROM members WHERE member_id = %s FOR UPDATE",
            (member_id,)
        )

        member = cursor.fetchone()

        if member is None:
            print("\nMember Not Found!")
            return

        print("\nMember Details:")
        print("Member ID:", member[0])
        print("Name:", member[1])
        print("Email:", member[2])
        print("Phone:", member[3])

        cursor.execute(
            "SELECT COUNT(*) FROM transactions WHERE member_id = %s",
            (member_id,)
        )

        transaction_count = cursor.fetchone()[0]

        if transaction_count > 0:
            print("\nCannot Delete Member!")
            print("Transaction History Exists.")
            return

        confirm = input(
            "\nAre you sure you want to delete this member? (yes/no): "
        ).strip().lower()

        if confirm == "yes":

            cursor.execute(
                "DELETE FROM members WHERE member_id = %s",
                (member_id,)
            )

            connection.commit()

            print("\nMember Deleted Successfully!")

        else:
            print("\nDeletion Cancelled!")

    except ValueError:
        print("Please enter a valid numeric Member ID.")

    except Exception as error:
        connection.rollback()
        print("Error:", error)

    finally:
        if cursor:
            cursor.close()
        connection.close()
