import sqlite3

from database import (
    create_database,
    add_student,
    view_students,
    search_student,
    update_student,
    delete_student
)


# Create database
create_database()


# 1. Add Student
def add_student_details():

    print("\n--- Add New Student ---")

    name = input("Enter student name: ")

    try:
        age = int(input("Enter student age: "))
    except ValueError:
        print("Please enter a valid age!")
        return

    email = input("Enter student email: ")
    course = input("Enter student course: ")

    try:
        add_student(name, age, email, course)
        print("\nStudent added successfully!")

    except sqlite3.IntegrityError:
        print("This email already exists!")


# 2. View Students
def display_students():

    print("\n--- Student Records ---")

    students = view_students()

    if not students:
        print("No student records found.")

    else:
        for student in students:
            print("----------------------")
            print("ID:", student[0])
            print("Name:", student[1])
            print("Age:", student[2])
            print("Email:", student[3])
            print("Course:", student[4])


# 3. Search Student
def search_student_details():

    print("\n--- Search Student ---")

    name = input("Enter student name to search: ")

    students = search_student(name)

    if students:
        for student in students:
            print("----------------------")
            print("ID:", student[0])
            print("Name:", student[1])
            print("Age:", student[2])
            print("Email:", student[3])
            print("Course:", student[4])

    else:
        print("Student not found!")


# 4. Update Student
def update_student_details():

    print("\n--- Update Student ---")

    try:
        student_id = int(input("Enter student ID to update: "))

        name = input("Enter new name: ")
        age = int(input("Enter new age: "))
        email = input("Enter new email: ")
        course = input("Enter new course: ")

        updated = update_student(
            student_id, name, age, email, course
        )

        if updated:
            print("Student updated successfully!")

        else:
            print("Student ID not found!")

    except ValueError:
        print("Please enter a valid ID and age!")

    except sqlite3.IntegrityError:
        print("This email already exists!")


# 5. Delete Student
def delete_student_details():

    print("\n--- Delete Student ---")

    try:
        student_id = int(input("Enter student ID to delete: "))

        confirm = input("Are you sure? (yes/no): ")

        if confirm.lower() == "yes":

            deleted = delete_student(student_id)

            if deleted:
                print("Student deleted successfully!")

            else:
                print("Student ID not found!")

        else:
            print("Delete cancelled!")

    except ValueError:
        print("Please enter a valid student ID!")


# Main Menu
while True:

    print("\n===== STUDENT MANAGEMENT SYSTEM =====")
    print("1. Add Student")
    print("2. View Students")
    print("3. Search Student")
    print("4. Update Student")
    print("5. Delete Student")
    print("6. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        add_student_details()

    elif choice == "2":
        display_students()

    elif choice == "3":
        search_student_details()

    elif choice == "4":
        update_student_details()

    elif choice == "5":
        delete_student_details()

    elif choice == "6":
        print("Thank you for using Student Management System!")
        break

    else:
        print("Invalid choice! Please try again.")