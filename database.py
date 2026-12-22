import sqlite3


# Create Database and Tables

def create_database():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    # Student Table

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            email TEXT UNIQUE,
            course TEXT
        )
    """)

    # Attendance Table

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL,
            UNIQUE(student_id, attendance_date),
            FOREIGN KEY(student_id) REFERENCES students(id)
        )
    """)
        # Courses Table

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT NOT NULL UNIQUE,
            duration TEXT,
            description TEXT
        )
    """)

    
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS faculty (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE,
                phone TEXT,
                department TEXT,
                designation TEXT
            )
        """)
            # Fees Table

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            total_fee REAL NOT NULL,
            amount_paid REAL DEFAULT 0,
            due_date TEXT,
            status TEXT DEFAULT 'Pending',
            FOREIGN KEY(student_id) REFERENCES students(id)
        )
    """)
     # Examination Table

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS examinations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exam_name TEXT NOT NULL,
            subject TEXT NOT NULL,
            exam_date TEXT NOT NULL,
            max_marks INTEGER NOT NULL
        )
    """)
            # Results Table

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            exam_id INTEGER NOT NULL,
            marks_obtained REAL NOT NULL,
            grade TEXT,
            FOREIGN KEY(student_id) REFERENCES students(id),
            FOREIGN KEY(exam_id) REFERENCES examinations(id)
        )
    """)
            # Timetable Table

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS timetable (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course TEXT NOT NULL,
            subject TEXT NOT NULL,
            faculty TEXT NOT NULL,
            day TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


# Add Student

def add_student(name, age, email, course):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO students (name, age, email, course)
        VALUES (?, ?, ?, ?)
    """, (name, age, email, course))

    conn.commit()
    conn.close()


# View Students

def view_students():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")

    students = cursor.fetchall()

    conn.close()

    return students


# Search Student

def search_student(name):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE name LIKE ?",
        ('%' + name + '%',)
    )

    students = cursor.fetchall()

    conn.close()

    return students


# Update Student

def update_student(student_id, name, age, email, course):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE students
        SET name=?, age=?, email=?, course=?
        WHERE id=?
    """, (name, age, email, course, student_id))

    conn.commit()

    updated = cursor.rowcount

    conn.close()

    return updated


# Delete Student

def delete_student(student_id):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM students WHERE id=?",
        (student_id,)
    )

    conn.commit()

    deleted = cursor.rowcount

    conn.close()

    return deleted


# Mark Attendance

def mark_attendance(student_id, attendance_date, status):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO attendance
        (student_id, attendance_date, status)
        VALUES (?, ?, ?)
        ON CONFLICT(student_id, attendance_date)
        DO UPDATE SET status=excluded.status
    """, (student_id, attendance_date, status))

    conn.commit()
    conn.close()


# View Attendance

def view_attendance(attendance_date):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT students.id, students.name,
               students.course, attendance.status
        FROM students
        LEFT JOIN attendance
        ON students.id = attendance.student_id
        AND attendance.attendance_date = ?
    """, (attendance_date,))

    records = cursor.fetchall()

    conn.close()

    return records
# CALCULATE STUDENT ATTENDANCE PERCENTAGE

def attendance_percentage():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            students.id,
            students.name,
            students.course,

            COUNT(attendance.id) AS total_days,

            SUM(
                CASE
                    WHEN attendance.status = 'Present'
                    THEN 1
                    ELSE 0
                END
            ) AS present_days,

            SUM(
                CASE
                    WHEN attendance.status = 'Absent'
                    THEN 1
                    ELSE 0
                END
            ) AS absent_days

        FROM students

        LEFT JOIN attendance
        ON students.id = attendance.student_id

        GROUP BY students.id

    """)

    records = cursor.fetchall()

    conn.close()

    result = []

    for student in records:

        student_id = student[0]
        name = student[1]
        course = student[2]
        total_days = student[3]
        present_days = student[4] or 0
        absent_days = student[5] or 0

        if total_days > 0:
            percentage = (present_days / total_days) * 100
        else:
            percentage = 0

        result.append((
            student_id,
            name,
            course,
            total_days,
            present_days,
            absent_days,
            round(percentage, 2)
        ))

    return result
# MONTHLY ATTENDANCE REPORT

def monthly_attendance_report(month, year):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            students.id,
            students.name,
            students.course,

            COUNT(attendance.id) AS total_days,

            SUM(
                CASE
                    WHEN attendance.status = 'Present'
                    THEN 1 ELSE 0
                END
            ) AS present_days,

            SUM(
                CASE
                    WHEN attendance.status = 'Absent'
                    THEN 1 ELSE 0
                END
            ) AS absent_days

        FROM students

        LEFT JOIN attendance
        ON students.id = attendance.student_id
        AND strftime('%m', attendance.attendance_date) = ?
        AND strftime('%Y', attendance.attendance_date) = ?

        GROUP BY students.id

    """, (month, year))

    records = cursor.fetchall()

    conn.close()

    result = []

    for student in records:

        total_days = student[3]
        present_days = student[4] or 0
        absent_days = student[5] or 0

        if total_days > 0:
            percentage = (present_days / total_days) * 100
        else:
            percentage = 0

        result.append((
            student[0],
            student[1],
            student[2],
            total_days,
            present_days,
            absent_days,
            round(percentage, 2)
        ))

    return result
def dashboard_statistics(today):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM attendance
        WHERE attendance_date = ? AND status = 'Present'
    """, (today,))
    present_today = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM attendance
        WHERE attendance_date = ? AND status = 'Absent'
    """, (today,))
    absent_today = cursor.fetchone()[0]

    cursor.execute("""
        SELECT
            AVG(
                CASE
                    WHEN total_days > 0
                    THEN (present_days * 100.0 / total_days)
                    ELSE 0
                END
            )
        FROM (
            SELECT
                students.id,
                COUNT(attendance.id) AS total_days,
                SUM(
                    CASE WHEN attendance.status = 'Present'
                    THEN 1 ELSE 0 END
                ) AS present_days
            FROM students
            LEFT JOIN attendance
            ON students.id = attendance.student_id
            GROUP BY students.id
        )
    """)

    average_percentage = cursor.fetchone()[0] or 0

    conn.close()

    return (
        total_students,
        present_today,
        absent_today,
        round(average_percentage, 2)
    )

def get_student(student_id):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    )

    student = cursor.fetchone()

    conn.close()

    return student
# Add Course

def add_course(course_name, duration, description):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO courses (course_name, duration, description)
        VALUES (?, ?, ?)
    """, (course_name, duration, description))

    conn.commit()
    conn.close()


# View All Courses

def view_courses():
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM courses")
    courses = cursor.fetchall()

    conn.close()
    return courses


# Search Course

def search_course(course_name):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM courses WHERE course_name LIKE ?",
        ('%' + course_name + '%',)
    )

    courses = cursor.fetchall()

    conn.close()
    return courses


# Update Course

def update_course(course_id, course_name, duration, description):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE courses
        SET course_name = ?, duration = ?, description = ?
        WHERE id = ?
    """, (course_name, duration, description, course_id))

    conn.commit()
    conn.close()


# Delete Course

def delete_course(course_id):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM courses WHERE id = ?",
        (course_id,)
    )

    conn.commit()
    conn.close()
    
# Faculty Management Functions

def add_faculty(name, email, phone, department, designation):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO faculty (name, email, phone, department, designation)
        VALUES (?, ?, ?, ?, ?)
    """, (name, email, phone, department, designation))

    conn.commit()
    conn.close()


def view_faculty():
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM faculty")
    faculty_list = cursor.fetchall()

    conn.close()
    return faculty_list


def search_faculty(name):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM faculty WHERE name LIKE ?",
        ('%' + name + '%',)
    )

    faculty_list = cursor.fetchall()
    conn.close()

    return faculty_list


def update_faculty(faculty_id, name, email, phone, department, designation):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE faculty
        SET name=?, email=?, phone=?, department=?, designation=?
        WHERE id=?
    """, (name, email, phone, department, designation, faculty_id))

    conn.commit()
    conn.close()


def delete_faculty(faculty_id):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM faculty WHERE id=?",
        (faculty_id,)
    )

    conn.commit()
    conn.close()
    # Fees Management Functions

def add_fee(student_id, total_fee, amount_paid, due_date):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    status = "Paid" if amount_paid >= total_fee else "Pending"

    cursor.execute("""
        INSERT INTO fees (student_id, total_fee, amount_paid, due_date, status)
        VALUES (?, ?, ?, ?, ?)
    """, (student_id, total_fee, amount_paid, due_date, status))

    conn.commit()
    conn.close()


def view_fees():
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT fees.id, students.name, fees.total_fee,
               fees.amount_paid, fees.due_date, fees.status
        FROM fees
        JOIN students ON fees.student_id = students.id
    """)

    fee_list = cursor.fetchall()
    conn.close()

    return fee_list


def search_fees(student_name):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT fees.id, students.name, fees.total_fee,
               fees.amount_paid, fees.due_date, fees.status
        FROM fees
        JOIN students ON fees.student_id = students.id
        WHERE students.name LIKE ?
    """, ('%' + student_name + '%',))

    fee_list = cursor.fetchall()
    conn.close()

    return fee_list


def update_fee(fee_id, amount_paid):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT total_fee FROM fees WHERE id = ?",
        (fee_id,)
    )

    result = cursor.fetchone()

    if result:
        total_fee = result[0]
        status = "Paid" if amount_paid >= total_fee else "Pending"

        cursor.execute("""
            UPDATE fees
            SET amount_paid = ?, status = ?
            WHERE id = ?
        """, (amount_paid, status, fee_id))

    conn.commit()
    conn.close()


def delete_fee(fee_id):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM fees WHERE id = ?",
        (fee_id,)
    )

    conn.commit()
    conn.close()
    
# Examination Management Functions

def add_examination(exam_name, subject, exam_date, max_marks):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO examinations
        (exam_name, subject, exam_date, max_marks)
        VALUES (?, ?, ?, ?)
    """, (exam_name, subject, exam_date, max_marks))

    conn.commit()
    conn.close()


def view_examinations():
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM examinations")

    exam_list = cursor.fetchall()

    conn.close()

    return exam_list


def search_examinations(exam_name):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM examinations
        WHERE exam_name LIKE ?
    """, ('%' + exam_name + '%',))

    exam_list = cursor.fetchall()

    conn.close()

    return exam_list


def update_examination(exam_id, exam_name, subject, exam_date, max_marks):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE examinations
        SET exam_name = ?, subject = ?, exam_date = ?, max_marks = ?
        WHERE id = ?
    """, (exam_name, subject, exam_date, max_marks, exam_id))

    conn.commit()
    conn.close()


def delete_examination(exam_id):
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM examinations WHERE id = ?",
        (exam_id,)
    )

    conn.commit()
    conn.close()
    
# Results Management Functions


# 1. Add Student Result

def add_result(student_id, exam_id, marks_obtained, grade):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO results
        (student_id, exam_id, marks_obtained, grade)
        VALUES (?, ?, ?, ?)
    """, (student_id, exam_id, marks_obtained, grade))

    conn.commit()
    conn.close()


# 2. View All Results

def view_results():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT results.id, students.name,
               examinations.exam_name,
               examinations.max_marks,
               results.marks_obtained,
               results.grade
        FROM results
        JOIN students ON results.student_id = students.id
        JOIN examinations ON results.exam_id = examinations.id
    """)

    result_list = cursor.fetchall()

    conn.close()

    return result_list


# 3. Search Results

def search_results(student_name):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT results.id, students.name,
               examinations.exam_name,
               examinations.max_marks,
               results.marks_obtained,
               results.grade
        FROM results
        JOIN students ON results.student_id = students.id
        JOIN examinations ON results.exam_id = examinations.id
        WHERE students.name LIKE ?
    """, ('%' + student_name + '%',))

    result_list = cursor.fetchall()

    conn.close()

    return result_list


# 4. Update Result

def update_result(result_id, marks_obtained, grade):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE results
        SET marks_obtained = ?, grade = ?
        WHERE id = ?
    """, (marks_obtained, grade, result_id))

    conn.commit()
    conn.close()


# 5. Delete Result

def delete_result(result_id):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM results WHERE id = ?",
        (result_id,)
    )

    conn.commit()
    conn.close()
# Timetable Management Functions

# 1. Add Timetable
def add_timetable(course, subject, faculty, day, start_time, end_time):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO timetable
        (course, subject, faculty, day, start_time, end_time)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (course, subject, faculty, day, start_time, end_time))

    conn.commit()
    conn.close()


# 2. View Timetable
def view_timetable():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM timetable
        ORDER BY
        CASE day
            WHEN 'Monday' THEN 1
            WHEN 'Tuesday' THEN 2
            WHEN 'Wednesday' THEN 3
            WHEN 'Thursday' THEN 4
            WHEN 'Friday' THEN 5
            WHEN 'Saturday' THEN 6
            WHEN 'Sunday' THEN 7
        END,
        start_time
    """)

    timetable_list = cursor.fetchall()

    conn.close()

    return timetable_list


# 3. Search Timetable
def search_timetable(course):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM timetable
        WHERE course LIKE ?
        ORDER BY day, start_time
    """, ('%' + course + '%',))

    timetable_list = cursor.fetchall()

    conn.close()

    return timetable_list


# 4. Update Timetable
def update_timetable(timetable_id, course, subject,
                     faculty, day, start_time, end_time):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE timetable
        SET course = ?,
            subject = ?,
            faculty = ?,
            day = ?,
            start_time = ?,
            end_time = ?
        WHERE id = ?
    """, (course, subject, faculty, day,
          start_time, end_time, timetable_id))

    conn.commit()
    conn.close()


# 5. Delete Timetable
def delete_timetable(timetable_id):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM timetable WHERE id = ?",
        (timetable_id,)
    )

    conn.commit()
    conn.close()