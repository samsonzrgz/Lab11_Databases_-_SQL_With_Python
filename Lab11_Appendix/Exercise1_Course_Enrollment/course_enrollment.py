import sqlite3

# Connect to the database
conn = sqlite3.connect("course_enrollment.db")
cursor = conn.cursor()

# Enable foreign key constraints
cursor.execute("PRAGMA foreign_keys = ON")

# Create students table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL UNIQUE
)
""")

# Create courses table
cursor.execute("""
CREATE TABLE IF NOT EXISTS courses (
    course_id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_name TEXT NOT NULL UNIQUE
)
""")

# Create enrollments junction table
cursor.execute("""
CREATE TABLE IF NOT EXISTS enrollments (
    enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (course_id) REFERENCES courses(course_id),
    UNIQUE (student_id, course_id)
)
""")

conn.commit()

print("Database tables created successfully.")

# Predefined courses
def add_courses():
    courses = [
        ("BS Electronics Engineering",),
        ("BS Electrical Engineering",),
        ("BS Civil Engineering",),
        ("BS Mechanical Engineering",),
        ("BS Computer Engineering",)
    ]

    for course in courses:
        cursor.execute(
            "INSERT OR IGNORE INTO courses (course_name) VALUES (?)",
            course
        )

    conn.commit()


add_courses()

# Predefined students
def add_students():
    students = [
        ("Anna Reyes",),
        ("Carlos Dela Cruz",),
        ("Mika Santos",),
        ("John Mendoza",),
        ("Sofia Garcia",),
        ("Daniel Cruz",),
        ("Andrea Flores",),
        ("Joshua Tan",),
        ("Nicole Ramos",),
        ("Gabriel Torres",)
    ]

    for student in students:
        cursor.execute(
            "INSERT OR IGNORE INTO students (full_name) VALUES (?)",
            student
        )

    conn.commit()


add_students()

# Add sample enrollments
def add_sample_enrollments():
    enrollments = [
        (1, 1), (1, 2),
        (2, 1), (2, 3),
        (3, 2), (3, 4),
        (4, 1), (4, 5),
        (5, 3), (5, 4),
        (6, 2), (6, 5),
        (7, 1),
        (8, 3),
        (9, 4),
        (10, 5)
    ]

    for enrollment in enrollments:
        cursor.execute(
            "INSERT OR IGNORE INTO enrollments (student_id, course_id) VALUES (?, ?)",
            enrollment
        )

    conn.commit()


add_sample_enrollments()

# Register a new student
def register_student():
    full_name = input("Enter student full name: ").strip()

    if not full_name:
        print("Student name cannot be empty.")
        return

    try:
        cursor.execute(
            "INSERT INTO students (full_name) VALUES (?)",
            (full_name,)
        )
        conn.commit()
        print("Student registered successfully!")

    except sqlite3.IntegrityError:
        print("Student is already registered.")

# Display available courses
def view_courses():
    cursor.execute("SELECT * FROM courses")
    courses = cursor.fetchall()

    print("\nAVAILABLE COURSES")
    print("-------------------------")

    for course in courses:
        print(f"Course ID: {course[0]} | {course[1]}")

# Enroll a student in a course
def enroll_student():
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    print("\nREGISTERED STUDENTS")
    print("-------------------------")

    for student in students:
        print(f"Student ID: {student[0]} | {student[1]}")

    student_id = input("\nEnter Student ID: ").strip()

    if not student_id.isdigit():
        print("Invalid Student ID.")
        return

    cursor.execute(
        "SELECT * FROM students WHERE student_id = ?",
        (student_id,)
    )

    if cursor.fetchone() is None:
        print("Student not found.")
        return

    view_courses()

    course_id = input("\nEnter Course ID: ").strip()

    if not course_id.isdigit():
        print("Invalid Course ID.")
        return

    cursor.execute(
        "SELECT * FROM courses WHERE course_id = ?",
        (course_id,)
    )

    if cursor.fetchone() is None:
        print("Course not found.")
        return

    try:
        cursor.execute(
            "INSERT INTO enrollments (student_id, course_id) VALUES (?, ?)",
            (student_id, course_id)
        )
        conn.commit()
        print("Student enrolled successfully!")

    except sqlite3.IntegrityError:
        print("Warning: Student is already enrolled in this course.")

# View courses enrolled by a student
def view_student_enrollments():
    student_id = input("Enter Student ID: ").strip()

    if not student_id.isdigit():
        print("Invalid Student ID.")
        return

    cursor.execute(
        "SELECT full_name FROM students WHERE student_id = ?",
        (student_id,)
    )

    student = cursor.fetchone()

    if student is None:
        print("Student not found.")
        return

    cursor.execute("""
        SELECT courses.course_id, courses.course_name
        FROM enrollments
        JOIN courses ON enrollments.course_id = courses.course_id
        WHERE enrollments.student_id = ?
    """, (student_id,))

    courses = cursor.fetchall()

    print(f"\nCourses enrolled by {student[0]}:")

    if courses:
        for course in courses:
            print(f"{course[0]}. {course[1]}")
    else:
        print("No course enrollments found.")

# View students enrolled in a specific course
def view_course_students():
    view_courses()

    course_id = input("\nEnter Course ID: ").strip()

    if not course_id.isdigit():
        print("Invalid Course ID.")
        return

    cursor.execute(
        "SELECT course_name FROM courses WHERE course_id = ?",
        (course_id,)
    )
    course = cursor.fetchone()

    if course is None:
        print("Course not found.")
        return

    cursor.execute("""
        SELECT students.student_id, students.full_name
        FROM enrollments
        JOIN students ON enrollments.student_id = students.student_id
        WHERE enrollments.course_id = ?
    """, (course_id,))

    students = cursor.fetchall()

    print(f"\nStudents enrolled in {course[0]}:")

    if students:
        for student in students:
            print(f"Student ID: {student[0]} | {student[1]}")
    else:
        print("No students enrolled in this course.")

# Main menu
def main():
    while True:
        print("\n===== COURSE ENROLLMENT TRACKER =====")
        print("1. Register Student")
        print("2. View Available Courses")
        print("3. Enroll Student in a Course")
        print("4. View Courses Enrolled by a Student")
        print("5. View Students Enrolled in a Course")
        print("6. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            register_student()
        elif choice == "2":
            view_courses()
        elif choice == "3":
            enroll_student()
        elif choice == "4":
            view_student_enrollments()
        elif choice == "5":
            view_course_students()
        elif choice == "6":
            print("Exiting Course Enrollment Tracker...")
            break
        else:
            print("Invalid choice. Please try again.")

# Run the program
if __name__ == "__main__":
    try:
        main()
    finally:
        conn.close()

