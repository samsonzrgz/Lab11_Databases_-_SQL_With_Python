import sqlite3

# Connect to the database
conn = sqlite3.connect("attendance.db")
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

# Create attendance table
cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    attendance_date TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('Present', 'Absent')),
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    UNIQUE (student_id, attendance_date)
)
""")

conn.commit()

print("Attendance database tables created successfully.")

# Add predefined students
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

# Display registered students
def view_students():
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    print("\nREGISTERED STUDENTS")
    print("-------------------------")

    for student in students:
        print(f"Student ID: {student[0]} | Name: {student[1]}")

# Record student attendance
def mark_attendance():
    view_students()

    student_id = input("\nEnter Student ID: ").strip()

    if not student_id.isdigit():
        print("Invalid Student ID.")
        return

    cursor.execute(
        "SELECT * FROM students WHERE student_id = ?",
        (student_id,)
    )

    student = cursor.fetchone()

    if student is None:
        print("Student not found.")
        return

    attendance_date = input("Enter date (YYYY-MM-DD): ").strip()

    cursor.execute(
        "SELECT DATE(?)",
        (attendance_date,)
    )

    valid_date = cursor.fetchone()[0]

    if valid_date is None or valid_date != attendance_date:
        print("Invalid date. Use YYYY-MM-DD.")
        return

    status = input("Enter status (Present/Absent): ").strip().capitalize()

    if status not in ("Present", "Absent"):
        print("Invalid status. Enter Present or Absent.")
        return

    try:
        cursor.execute("""
            INSERT INTO attendance (student_id, attendance_date, status)
            VALUES (?, ?, ?)
        """, (student_id, attendance_date, status))

        conn.commit()
        print("Attendance recorded successfully!")

    except sqlite3.IntegrityError:
        print("Warning: Attendance for this student on this date already exists.")

# View attendance records
def view_attendance():
    print("\nVIEW ATTENDANCE")
    print("1. View by Student ID")
    print("2. View by Date")
    print("3. View All Records")

    choice = input("Choose an option: ").strip()

    if choice == "1":
        student_id = input("Enter Student ID: ").strip()

        if not student_id.isdigit():
            print("Invalid Student ID.")
            return

        cursor.execute("""
            SELECT students.full_name,
                   attendance.attendance_date,
                   attendance.status
            FROM attendance
            JOIN students
            ON attendance.student_id = students.student_id
            WHERE attendance.student_id = ?
            ORDER BY attendance.attendance_date
        """, (student_id,))

    elif choice == "2":
        attendance_date = input("Enter date (YYYY-MM-DD): ").strip()

        cursor.execute("""
            SELECT students.full_name,
                   attendance.attendance_date,
                   attendance.status
            FROM attendance
            JOIN students
            ON attendance.student_id = students.student_id
            WHERE DATE(attendance.attendance_date) = DATE(?)
            ORDER BY students.full_name
        """, (attendance_date,))

    elif choice == "3":
        cursor.execute("""
            SELECT students.full_name,
                   attendance.attendance_date,
                   attendance.status
            FROM attendance
            JOIN students
            ON attendance.student_id = students.student_id
            ORDER BY attendance.attendance_date, students.full_name
        """)

    else:
        print("Invalid choice.")
        return

    records = cursor.fetchall()

    print("\nATTENDANCE RECORDS")
    print("-------------------------")

    if records:
        for record in records:
            print(f"Name: {record[0]} | Date: {record[1]} | Status: {record[2]}")
    else:
        print("No attendance records found.")

# Display attendance summary
def attendance_summary():
    cursor.execute("""
        SELECT students.full_name,
               COUNT(attendance.attendance_id),
               SUM(CASE WHEN attendance.status = 'Present' THEN 1 ELSE 0 END),
               SUM(CASE WHEN attendance.status = 'Absent' THEN 1 ELSE 0 END)
        FROM students
        LEFT JOIN attendance
        ON students.student_id = attendance.student_id
        GROUP BY students.student_id
        ORDER BY students.full_name
    """)

    summaries = cursor.fetchall()

    print("\nATTENDANCE SUMMARY")
    print("----------------------------------------")

    for summary in summaries:
        print(
            f"Name: {summary[0]} | "
            f"Total: {summary[1]} | "
            f"Present: {summary[2]} | "
            f"Absent: {summary[3]}"
        )

# Main menu
def main():
    while True:
        print("\n===== ATTENDANCE RECORDING SYSTEM =====")
        print("1. View Registered Students")
        print("2. Mark Attendance")
        print("3. View Attendance Records")
        print("4. Attendance Summary")
        print("5. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            view_students()
        elif choice == "2":
            mark_attendance()
        elif choice == "3":
            view_attendance()
        elif choice == "4":
            attendance_summary()
        elif choice == "5":
            print("Exiting Attendance Recording System...")
            break
        else:
            print("Invalid choice. Please try again.")

# Run the program
if __name__ == "__main__":
    try:
        main()
    finally:
        conn.close()

