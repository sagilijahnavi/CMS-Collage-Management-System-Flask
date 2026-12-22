from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
import csv
import io
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date

from database import (
    create_database,
    add_student,
    view_students,
    update_student,
    delete_student,
    mark_attendance,
    view_attendance,
    attendance_percentage,
    monthly_attendance_report,
    dashboard_statistics,
    get_student,
    add_course,
    view_courses,
    search_course,
    update_course,
    delete_course,
    add_faculty,
    view_faculty,
    search_faculty,
    update_faculty,
    delete_faculty,
    add_fee,
    view_fees,
    search_fees,
    update_fee,
    delete_fee,
    add_examination,
    view_examinations,
    search_examinations,
    update_examination,
    delete_examination,
    add_result,
    view_results,
    search_results,
    update_result,
    delete_result,
    add_timetable,
    view_timetable,
    search_timetable,
    update_timetable,
    delete_timetable as delete_timetable_from_db
    
)

app = Flask(__name__)
app.secret_key = "student_management_secret"
@app.before_request
def require_login():

    allowed_endpoints = {"index", "register", "login", "static"}

    if request.endpoint not in allowed_endpoints and not session.get("logged_in"):
        return redirect(url_for("login"))

@app.route("/logout")
def logout():

    session.clear()

    flash("You have logged out successfully!")

    return redirect(url_for("login"))

# Create database tables
create_database()

# CREATE ADMIN USERS TABLE

def create_users_table():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


create_users_table()
@app.route("/")
def index():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]

    conn.close()

    if user_count == 0:
        return redirect(url_for("register"))

    return redirect(url_for("login"))
  
# ADMIN REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]

    if user_count >= 1:
        conn.close()
        flash("Admin account already exists. Please login.")
        return redirect(url_for("login"))

    if request.method == "POST":

        username = request.form["username"].strip()
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if len(username) < 3:
            conn.close()
            flash("Username must contain at least 3 characters.")
            return render_template("register.html")

        if len(password) < 8:
            conn.close()
            flash("Password must contain at least 8 characters.")
            return render_template("register.html")

        if password != confirm_password:
            conn.close()
            flash("Passwords do not match!")
            return render_template("register.html")

        hashed_password = generate_password_hash(password)

        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, hashed_password)
        )

        conn.commit()
        conn.close()

        flash("Admin account created successfully! Please login.")
        return redirect(url_for("login"))

    conn.close()

    return render_template("register.html")
    # Registration code
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"].strip()
        password = request.form["password"]

        conn = sqlite3.connect("students.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        )

        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[2], password):

            session["logged_in"] = True
            session["username"] = user[1]

            return redirect(url_for("home"))

        else:
            flash("Invalid username or password!")

    return render_template("login.html")


# HOME PAGE - ADD AND VIEW STUDENTS
@app.route("/home", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        name = request.form["name"]
        age = request.form["age"]
        email = request.form["email"]
        course = request.form["course"]

        try:
            add_student(name, int(age), email, course)
            flash("Student added successfully!")

        except ValueError:
            flash("Please enter a valid age!")

        except sqlite3.IntegrityError:
            flash("This email already exists!")

        return redirect(url_for("home"))

    # Get all students
    students = view_students()

    # Connect to database
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    # Total students
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    # Present students today
    today = date.today().isoformat()

    cursor.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE attendance_date = ?
        AND status = 'Present'
    """, (today,))

    present_today = cursor.fetchone()[0]

    # Total courses
    cursor.execute("SELECT COUNT(*) FROM courses")
    total_courses = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        students=students,
        total_students=total_students,
        present_today=present_today,
        total_courses=total_courses
    )

# SEARCH STUDENTS
@app.route("/search")
def search_students():

    name = request.args.get("name", "")

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE name LIKE ?",
        ('%' + name + '%',)
    )

    students = cursor.fetchall()

    today = date.today().isoformat()

    cursor.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE attendance_date = ? AND status = 'Present'
    """, (today,))

    present_today = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM courses")
    total_courses = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        students=students,
        search_name=name,
        present_today=present_today,
        total_courses=total_courses
    )


# EDIT STUDENT

@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    if request.method == "POST":

        name = request.form["name"]
        age = request.form["age"]
        email = request.form["email"]
        course = request.form["course"]

        try:
            update_student(student_id, name, int(age), email, course)
            flash("Student details updated successfully!")
            conn.close()
            return redirect(url_for("home"))

        except ValueError:
            flash("Please enter a valid age!")

        except sqlite3.IntegrityError:
            flash("This email already exists!")

    cursor.execute(
        "SELECT * FROM students WHERE id=?",
        (student_id,)
    )

    student = cursor.fetchone()
    conn.close()

    if student is None:
        return "Student not found!"

    return render_template("edit.html", student=student)


# DELETE STUDENT

@app.route("/delete/<int:student_id>", methods=["POST"])
def remove_student(student_id):

    delete_student(student_id)

    flash("Student deleted successfully!")

    return redirect(url_for("home"))

# ATTENDANCE MANAGEMENT - ALL THREE FEATURES

@app.route("/attendance", methods=["GET", "POST"])
def attendance():

    selected_date = date.today().isoformat()

    selected_month = date.today().strftime("%m")
    selected_year = date.today().strftime("%Y")

    active_tab = request.args.get("tab", "daily")

    if request.method == "POST":

        action = request.form.get("action")

        if action == "save_attendance":

            selected_date = request.form["attendance_date"]

            students = view_students()

            for student in students:

                status = request.form.get(
                    f"status_{student[0]}"
                )

                if status:

                    mark_attendance(
                        student[0],
                        selected_date,
                        status
                    )

            flash("Attendance saved successfully!")

            active_tab = "daily"

        elif action == "monthly_report":

            selected_month = request.form["month"]
            selected_year = request.form["year"]

            active_tab = "monthly"

    # Daily Attendance
    records = view_attendance(selected_date)

    # Percentage Report
    percentage_records = attendance_percentage()

    # Monthly Report
    monthly_records = monthly_attendance_report(
        selected_month,
        selected_year
    )

    return render_template(
        "attendance.html",
        records=records,
        percentage_records=percentage_records,
        monthly_records=monthly_records,
        selected_date=selected_date,
        selected_month=selected_month,
        selected_year=selected_year,
        active_tab=active_tab
    )


# MONTHLY ATTENDANCE REPORT

    
@app.route("/dashboard")
def dashboard():
    today = date.today().isoformat()

    statistics = dashboard_statistics(today)

    return render_template(
        "dashboard.html",
        statistics=statistics
    ) 
    
@app.route("/courses", methods=["GET", "POST"])
def courses():
    if request.method == "POST":

        course_name = request.form["course_name"]
        duration = request.form["duration"]
        description = request.form["description"]

        add_course(course_name, duration, description)

        flash("Course added successfully!")

        return redirect(url_for("courses"))

    search = request.args.get("search", "")

    if search:
        course_list = search_course(search)
    else:
        course_list = view_courses()

    return render_template(
        "courses.html",
        courses=course_list
    )
@app.route("/edit-course/<int:course_id>", methods=["GET", "POST"])
def edit_course(course_id):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    if request.method == "POST":

        course_name = request.form["course_name"]
        duration = request.form["duration"]
        description = request.form["description"]

        update_course(
            course_id,
            course_name,
            duration,
            description
        )

        flash("Course updated successfully!")

        conn.close()
        return redirect(url_for("courses"))

    cursor.execute(
        "SELECT * FROM courses WHERE id = ?",
        (course_id,)
    )

    course = cursor.fetchone()
    conn.close()

    return render_template(
        "edit_course.html",
        course=course
    )
@app.route("/delete-course/<int:course_id>", methods=["POST"])
def remove_course(course_id):

    delete_course(course_id)

    flash("Course deleted successfully!")

    return redirect(url_for("courses"))       
    
@app.route("/view-student/<int:student_id>")
def view_student(student_id):

    student = get_student(student_id)

    if student is None:
        flash("Student not found!")
        return redirect(url_for("home"))

    return render_template(
        "student_profile.html",
        student=student
    )  

# Faculty Management

@app.route("/faculty", methods=["GET", "POST"])
def faculty():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        department = request.form["department"]
        designation = request.form["designation"]

        add_faculty(name, email, phone, department, designation)

        flash("Faculty added successfully!")

        return redirect(url_for("faculty"))

    search = request.args.get("search", "")

    if search:
        faculty_list = search_faculty(search)
    else:
        faculty_list = view_faculty()

    return render_template(
        "faculty.html",
        faculty=faculty_list
    ) 
    
# Edit Faculty

@app.route("/edit-faculty/<int:faculty_id>", methods=["GET", "POST"])
def edit_faculty(faculty_id):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        department = request.form["department"]
        designation = request.form["designation"]

        update_faculty(
            faculty_id, name, email, phone, department, designation
        )

        flash("Faculty updated successfully!")

        return redirect(url_for("faculty"))

    cursor.execute(
        "SELECT * FROM faculty WHERE id=?",
        (faculty_id,)
    )

    member = cursor.fetchone()
    conn.close()

    return render_template("edit_faculty.html", member=member)


# Delete Faculty

@app.route("/delete-faculty/<int:faculty_id>", methods=["POST"])
def remove_faculty(faculty_id):

    delete_faculty(faculty_id)

    flash("Faculty deleted successfully!")

    return redirect(url_for("faculty"))

# Fees Management

@app.route("/fees", methods=["GET", "POST"])
def fees():

    if request.method == "POST":

        student_id = request.form["student_id"]
        total_fee = float(request.form["total_fee"])
        amount_paid = float(request.form["amount_paid"])
        due_date = request.form["due_date"]

        if amount_paid > total_fee:
            flash("Amount paid cannot exceed total fee!")
            return redirect(url_for("fees"))

        add_fee(student_id, total_fee, amount_paid, due_date)

        flash("Fee record added successfully!")

        return redirect(url_for("fees"))

    search = request.args.get("search", "")

    if search:
        fee_list = search_fees(search)
    else:
        fee_list = view_fees()

    return render_template(
        "fees.html",
        fees=fee_list
    )
    
# Edit Fee

@app.route("/edit-fee/<int:fee_id>", methods=["GET", "POST"])
def edit_fee(fee_id):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    if request.method == "POST":

        amount_paid = float(request.form["amount_paid"])

        cursor.execute(
            "SELECT total_fee FROM fees WHERE id = ?",
            (fee_id,)
        )

        result = cursor.fetchone()

        if result:
            total_fee = result[0]

            if amount_paid > total_fee:
                conn.close()
                flash("Amount paid cannot exceed total fee!")
                return redirect(url_for("fees"))

            update_fee(fee_id, amount_paid)

        conn.close()

        flash("Fee record updated successfully!")
        return redirect(url_for("fees"))

    cursor.execute(
        "SELECT * FROM fees WHERE id = ?",
        (fee_id,)
    )

    fee = cursor.fetchone()
    conn.close()

    return render_template("edit_fee.html", fee=fee)


# Delete Fee

@app.route("/delete-fee/<int:fee_id>", methods=["POST"])
def remove_fee(fee_id):

    delete_fee(fee_id)

    flash("Fee record deleted successfully!")

    return redirect(url_for("fees"))

# Examination Management

@app.route("/examinations", methods=["GET", "POST"])
def examinations():

    if request.method == "POST":

        exam_name = request.form["exam_name"]
        subject = request.form["subject"]
        exam_date = request.form["exam_date"]
        max_marks = int(request.form["max_marks"])

        add_examination(
            exam_name,
            subject,
            exam_date,
            max_marks
        )

        flash("Examination added successfully!")

        return redirect(url_for("examinations"))

    search = request.args.get("search", "")

    if search:
        exam_list = search_examinations(search)
    else:
        exam_list = view_examinations()

    return render_template(
        "examinations.html",
        exams=exam_list
    )
# Delete Examination

@app.route("/delete-examination/<int:exam_id>", methods=["POST"])
def remove_examination(exam_id):

    delete_examination(exam_id)

    flash("Examination deleted successfully!")

    return redirect(url_for("examinations"))

# Edit Examination

@app.route("/edit-examination/<int:exam_id>", methods=["GET", "POST"])
def edit_examination(exam_id):

    if request.method == "POST":

        exam_name = request.form["exam_name"]
        subject = request.form["subject"]
        exam_date = request.form["exam_date"]
        max_marks = int(request.form["max_marks"])

        update_examination(
            exam_id,
            exam_name,
            subject,
            exam_date,
            max_marks
        )

        flash("Examination updated successfully!")

        return redirect(url_for("examinations"))

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM examinations WHERE id = ?",
        (exam_id,)
    )

    exam = cursor.fetchone()

    conn.close()

    return render_template(
        "edit_examination.html",
        exam=exam
    )

# Results Management

@app.route("/results", methods=["GET", "POST"])
def results():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    if request.method == "POST":

        student_id = request.form["student_id"]
        exam_id = request.form["exam_id"]
        marks = float(request.form["marks_obtained"])

        cursor.execute(
            "SELECT max_marks FROM examinations WHERE id = ?",
            (exam_id,)
        )
        exam = cursor.fetchone()

        if exam is None or marks < 0 or marks > exam[0]:
            conn.close()
            flash("Please enter valid marks.")
            return redirect(url_for("results"))

        percentage = (marks / exam[0]) * 100

        if percentage >= 90:
            grade = "A+"
        elif percentage >= 80:
            grade = "A"
        elif percentage >= 70:
            grade = "B"
        elif percentage >= 60:
            grade = "C"
        elif percentage >= 50:
            grade = "D"
        else:
            grade = "F"

        conn.close()

        add_result(student_id, exam_id, marks, grade)

        return redirect(url_for("results"))

    search = request.args.get("search", "")

    cursor.execute("SELECT id, name FROM students")
    students = cursor.fetchall()

    cursor.execute("""
        SELECT id, exam_name, subject, max_marks
        FROM examinations
    """)
    examinations = cursor.fetchall()

    conn.close()

    if search:
        results_list = search_results(search)
    else:
        results_list = view_results()

    return render_template(
        "results.html",
        students=students,
        examinations=examinations,
        results=results_list
    )
@app.route("/delete-result/<int:result_id>", methods=["POST"])
def delete_result_route(result_id):

    delete_result(result_id)

    flash("Result deleted successfully!")

    return redirect(url_for("results"))

@app.route("/edit-result/<int:result_id>", methods=["GET", "POST"])
def edit_result(result_id):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    if request.method == "POST":

        marks = float(request.form["marks_obtained"])

        cursor.execute("""
            SELECT examinations.max_marks
            FROM results
            JOIN examinations
            ON results.exam_id = examinations.id
            WHERE results.id = ?
        """, (result_id,))

        exam = cursor.fetchone()

        if exam is None or marks < 0 or marks > exam[0]:
            conn.close()
            flash("Please enter valid marks.")
            return redirect(url_for("edit_result", result_id=result_id))

        percentage = (marks / exam[0]) * 100

        if percentage >= 90:
            grade = "A+"
        elif percentage >= 80:
            grade = "A"
        elif percentage >= 70:
            grade = "B"
        elif percentage >= 60:
            grade = "C"
        elif percentage >= 50:
            grade = "D"
        else:
            grade = "F"

        conn.close()

        update_result(result_id, marks, grade)

        flash("Result updated successfully!")

        return redirect(url_for("results"))

    cursor.execute("""
        SELECT results.id, students.name,
               examinations.exam_name,
               examinations.max_marks,
               results.marks_obtained
        FROM results
        JOIN students ON results.student_id = students.id
        JOIN examinations ON results.exam_id = examinations.id
        WHERE results.id = ?
    """, (result_id,))

    result = cursor.fetchone()
    conn.close()

    return render_template("edit_result.html", result=result)
# Timetable Management

@app.route("/timetable", methods=["GET", "POST"])
def timetable():

    if request.method == "POST":

        course = request.form["course"]
        subject = request.form["subject"]
        faculty = request.form["faculty"]
        day = request.form["day"]
        start_time = request.form["start_time"]
        end_time = request.form["end_time"]

        if end_time <= start_time:
            return "End time must be later than start time."

        add_timetable(
            course,
            subject,
            faculty,
            day,
            start_time,
            end_time
        )

        return redirect(url_for("timetable"))

    search = request.args.get("search", "")

    if search:
        timetable_list = search_timetable(search)
    else:
        timetable_list = view_timetable()

    return render_template(
        "timetable.html",
        timetable=timetable_list
    )
@app.route("/edit-timetable/<int:timetable_id>", methods=["GET", "POST"])
def edit_timetable(timetable_id):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    if request.method == "POST":

        course = request.form["course"]
        subject = request.form["subject"]
        faculty = request.form["faculty"]
        day = request.form["day"]
        start_time = request.form["start_time"]
        end_time = request.form["end_time"]

        conn.close()

        if end_time <= start_time:
            return "End time must be later than start time."

        update_timetable(
            timetable_id,
            course,
            subject,
            faculty,
            day,
            start_time,
            end_time
        )

        return redirect(url_for("timetable"))

    cursor.execute(
        "SELECT * FROM timetable WHERE id = ?",
        (timetable_id,)
    )

    item = cursor.fetchone()
    conn.close()

    return render_template(
        "edit_timetable.html",
        item=item
    )
@app.route("/delete-timetable/<int:timetable_id>", methods=["POST"])
def delete_timetable_route(timetable_id):

    delete_timetable_from_db(timetable_id)

    return redirect(url_for("timetable"))

# REPORTS MANAGEMENT

@app.route("/reports")
def reports():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    # Student Summary
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM courses")
    total_courses = cursor.fetchone()[0]

    # Attendance Summary
    cursor.execute("SELECT COUNT(*) FROM attendance")
    total_attendance = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM attendance
        WHERE status = 'Present'
    """)
    present_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM attendance
        WHERE status = 'Absent'
    """)
    absent_count = cursor.fetchone()[0]

    # Fees Summary
    cursor.execute("""
        SELECT
            COALESCE(SUM(total_fee), 0),
            COALESCE(SUM(amount_paid), 0)
        FROM fees
    """)
    total_fee, total_paid = cursor.fetchone()

    pending_fee = total_fee - total_paid

    # Examination Summary
    cursor.execute("SELECT COUNT(*) FROM examinations")
    total_examinations = cursor.fetchone()[0]

    # Results Summary
    cursor.execute("SELECT COUNT(*) FROM results")
    total_results = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM results
        WHERE grade = 'F'
    """)
    failed_students = cursor.fetchone()[0]

    passed_students = total_results - failed_students

    conn.close()

    return render_template(
        "reports.html",
        total_students=total_students,
        total_courses=total_courses,
        total_attendance=total_attendance,
        present_count=present_count,
        absent_count=absent_count,
        total_fee=total_fee,
        total_paid=total_paid,
        pending_fee=pending_fee,
        total_examinations=total_examinations,
        total_results=total_results,
        passed_students=passed_students,
        failed_students=failed_students
    )
# DOWNLOAD REPORTS AS CSV

@app.route("/download-reports")
def download_reports():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["College Management System - Reports"])
    writer.writerow(["Report Type", "Description", "Value"])

    # Student Report
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM courses")
    total_courses = cursor.fetchone()[0]

    writer.writerow(["Student Report", "Total Students", total_students])
    writer.writerow(["Student Report", "Total Courses", total_courses])

    # Attendance Report
    cursor.execute("SELECT COUNT(*) FROM attendance")
    total_attendance = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM attendance
        WHERE status = 'Present'
    """)
    present_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM attendance
        WHERE status = 'Absent'
    """)
    absent_count = cursor.fetchone()[0]

    writer.writerow(["Attendance Report", "Total Records", total_attendance])
    writer.writerow(["Attendance Report", "Present", present_count])
    writer.writerow(["Attendance Report", "Absent", absent_count])

    # Fees Report
    cursor.execute("""
        SELECT COALESCE(SUM(total_fee), 0),
               COALESCE(SUM(amount_paid), 0)
        FROM fees
    """)

    total_fee, total_paid = cursor.fetchone()
    pending_fee = total_fee - total_paid

    writer.writerow(["Fees Report", "Total Fees", total_fee])
    writer.writerow(["Fees Report", "Amount Paid", total_paid])
    writer.writerow(["Fees Report", "Pending Fees", pending_fee])

    # Examination Report
    cursor.execute("SELECT COUNT(*) FROM examinations")
    total_examinations = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM results")
    total_results = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM results
        WHERE grade = 'F'
    """)
    failed_students = cursor.fetchone()[0]

    passed_students = total_results - failed_students

    writer.writerow(["Examination Report", "Total Examinations", total_examinations])
    writer.writerow(["Examination Report", "Total Results", total_results])
    writer.writerow(["Examination Report", "Passed", passed_students])
    writer.writerow(["Examination Report", "Failed", failed_students])

    conn.close()

    response = make_response("\ufeff" + output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=college_reports.csv"
    response.headers["Content-Type"] = "text/csv; charset=utf-8"

    return response
# RUN APPLICATIOn
if __name__ == "__main__":
    app.run(debug=True)