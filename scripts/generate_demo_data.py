import base64
import hashlib
import shutil
import sqlite3
from pathlib import Path
from datetime import datetime


ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "UniCore.db"
BACKUP_PATH = ROOT / "database" / "UniCore_before_demo_data.db"

DEMO_PASSWORD = "UniCore@2026"
ITERATIONS = 260000


def password_hash(password, salt):
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        ITERATIONS,
    )
    encoded = base64.b64encode(digest).decode("ascii")
    return f"pbkdf2_sha256${ITERATIONS}${salt}${encoded}"


def get_id(db, table, column, value):
    row = db.execute(
        f"SELECT id FROM {table} WHERE {column} = ?",
        (value,),
    ).fetchone()
    if not row:
        raise RuntimeError(f"Missing {table}: {value}")
    return row[0]


def main():
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")

    db = sqlite3.connect(DB_PATH)
    db.execute("PRAGMA foreign_keys = ON")

    # Keep a database backup before making any changes.
    if not BACKUP_PATH.exists():
        backup = sqlite3.connect(BACKUP_PATH)
        db.backup(backup)
        backup.close()
        print(f"Backup created: {BACKUP_PATH}")

    first_names = [
        "علی", "محمد", "رضا", "امیر", "حسین",
        "مهدی", "پارسا", "آرمان", "نیما", "سینا",
        "زهرا", "فاطمه", "نگار", "مریم", "نازنین",
        "سارا", "ریحانه", "هستی", "ترانه", "الهام",
    ]

    last_names = [
        "محمدی", "احمدی", "رضایی", "کریمی", "حسینی",
        "مرادی", "جعفری", "موسوی", "صادقی", "کاظمی",
        "رحیمی", "اکبری", "قاسمی", "نوری", "حیدری",
        "عباسی", "رستمی", "یزدانی", "امیری", "شریفی",
    ]

    instructor_names = [
        "دکتر علی رضایی", "دکتر مریم محمدی",
        "دکتر حسین کریمی", "دکتر زهرا احمدی",
        "دکتر امیر حسینی", "دکتر سارا مرادی",
        "دکتر رضا جعفری", "دکتر نگار موسوی",
        "دکتر محمد صادقی", "دکتر نازنین کاظمی",
        "دکتر مهدی رحیمی", "دکتر الهام اکبری",
        "دکتر پارسا قاسمی", "دکتر فاطمه نوری",
        "دکتر نیما حیدری", "دکتر ترانه عباسی",
        "دکتر سینا رستمی", "دکتر ریحانه یزدانی",
        "دکتر آرمان امیری", "دکتر هستی شریفی",
    ]

    departments = [
        ("CS", "مهندسی کامپیوتر", "Computer Science"),
        ("EE", "مهندسی برق", "Electrical Engineering"),
        ("MATH", "علوم ریاضی", "Mathematical Sciences"),
        ("BUS", "مدیریت و کسب‌وکار", "Business Administration"),
    ]

    programs = [
        ("CS-BSC", "مهندسی کامپیوتر", "Computer Engineering", "bachelor", "CS"),
        ("CS-MSC", "مهندسی کامپیوتر - کارشناسی ارشد", "Computer Engineering MSc", "master", "CS"),
        ("EE-BSC", "مهندسی برق", "Electrical Engineering", "bachelor", "EE"),
        ("MATH-BSC", "ریاضیات و کاربردها", "Applied Mathematics", "bachelor", "MATH"),
        ("IT-BSC", "فناوری اطلاعات", "Information Technology", "bachelor", "CS"),
        ("BUS-BSC", "مدیریت کسب‌وکار", "Business Administration", "bachelor", "BUS"),
    ]

    course_names = [
        ("مبانی برنامه‌نویسی", "Programming Fundamentals"),
        ("ساختمان داده", "Data Structures"),
        ("طراحی الگوریتم", "Algorithm Design"),
        ("ریاضیات گسسته", "Discrete Mathematics"),
        ("پایگاه داده", "Database Systems"),
        ("سیستم‌عامل", "Operating Systems"),
        ("شبکه‌های کامپیوتری", "Computer Networks"),
        ("مهندسی نرم‌افزار", "Software Engineering"),
        ("هوش مصنوعی", "Artificial Intelligence"),
        ("آمار و احتمال", "Probability and Statistics"),
        ("زبان تخصصی", "Technical English"),
        ("روش تحقیق", "Research Methods"),
        ("مدارهای الکتریکی", "Electrical Circuits"),
        ("مبانی اقتصاد", "Principles of Economics"),
        ("مدیریت پروژه", "Project Management"),
    ]

    try:
        with db:
            roles = {
                row[0]: row[1]
                for row in db.execute("SELECT code, id FROM roles")
            }

            for required in ("student", "instructor"):
                if required not in roles:
                    raise RuntimeError(f"Role '{required}' is missing")

            # Departments
            for code, name_fa, name_en in departments:
                db.execute(
                    """
                    INSERT OR IGNORE INTO departments
                    (code, name_fa, name_en)
                    VALUES (?, ?, ?)
                    """,
                    (code, name_fa, name_en),
                )

            department_ids = {
                code: get_id(db, "departments", "code", code)
                for code, _, _ in departments
            }

            # Programs
            for code, name_fa, name_en, degree, department in programs:
                db.execute(
                    """
                    INSERT OR IGNORE INTO programs
                    (department_id, code, name_fa, name_en,
                     degree_level, total_credits)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        department_ids[department],
                        code,
                        name_fa,
                        name_en,
                        degree,
                        140 if degree == "bachelor" else 36,
                    ),
                )

            program_ids = {
                code: get_id(db, "programs", "code", code)
                for code, *_ in programs
            }

            # Instructors and their login accounts
            instructor_ids_by_department = {
                code: [] for code, _, _ in departments
            }

            for i in range(1, 21):
                department = departments[(i - 1) % len(departments)][0]
                email = f"demo.instructor{i:02d}@unicore.local"
                name = instructor_names[i - 1]

                db.execute(
                    """
                    INSERT OR IGNORE INTO users
                    (email, password_hash, full_name, preferred_locale, is_active)
                    VALUES (?, ?, ?, 'fa', 1)
                    """,
                    (email, password_hash(DEMO_PASSWORD, f"unicore-ins-{i:03d}"), name),
                )

                user_id = get_id(db, "users", "email", email)

                db.execute(
                    """
                    INSERT OR IGNORE INTO user_roles (user_id, role_id)
                    VALUES (?, ?)
                    """,
                    (user_id, roles["instructor"]),
                )

                db.execute(
                    """
                    INSERT OR IGNORE INTO instructors
                    (user_id, department_id, employee_number,
                     academic_rank, hired_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        user_id,
                        department_ids[department],
                        f"DEMO-INS-{i:03d}",
                        "assistant_professor",
                        "2022-09-01",
                    ),
                )

                instructor_id = get_id(
                    db, "instructors", "employee_number",
                    f"DEMO-INS-{i:03d}"
                )
                instructor_ids_by_department[department].append(instructor_id)

            # Students and their login accounts
            student_ids_by_department = {
                code: [] for code, _, _ in departments
            }

            for i in range(1, 121):
                program_code = programs[(i - 1) % len(programs)][0]
                department = next(
                    p[4] for p in programs if p[0] == program_code
                )

                email = f"demo.student{i:03d}@unicore.local"
                name = (
                    f"{first_names[(i - 1) % len(first_names)]} "
                    f"{last_names[((i - 1) // len(first_names)) % len(last_names)]}"
                )

                db.execute(
                    """
                    INSERT OR IGNORE INTO users
                    (email, password_hash, full_name, preferred_locale, is_active)
                    VALUES (?, ?, ?, 'fa', 1)
                    """,
                    (email, password_hash(DEMO_PASSWORD, f"unicore-stu-{i:03d}"), name),
                )

                user_id = get_id(db, "users", "email", email)

                db.execute(
                    """
                    INSERT OR IGNORE INTO user_roles (user_id, role_id)
                    VALUES (?, ?)
                    """,
                    (user_id, roles["student"]),
                )

                db.execute(
                    """
                    INSERT OR IGNORE INTO students
                    (user_id, program_id, student_number, entry_year, status)
                    VALUES (?, ?, ?, ?, 'active')
                    """,
                    (
                        user_id,
                        program_ids[program_code],
                        f"DEMO-STU-{i:03d}",
                        2024 + (i % 3),
                    ),
                )

                student_id = get_id(
                    db, "students", "student_number",
                    f"DEMO-STU-{i:03d}"
                )
                student_ids_by_department[department].append(student_id)

            # Generate 60 additional courses: 15 per department.
            course_ids_by_department = {
                code: [] for code, _, _ in departments
            }

            for department, _, _ in departments:
                for i, (title_fa, title_en) in enumerate(course_names, 1):
                    course_code = f"DEMO-{department}-{i:02d}"

                    db.execute(
                        """
                        INSERT OR IGNORE INTO courses
                        (department_id, course_code, title_fa, title_en,
                         credits, pass_mark, is_active)
                        VALUES (?, ?, ?, ?, 3, 50, 1)
                        """,
                        (
                            department_ids[department],
                            course_code,
                            title_fa,
                            title_en,
                        ),
                    )

                    course_id = get_id(
                        db, "courses", "course_code", course_code
                    )
                    course_ids_by_department[department].append(course_id)

            # Associate courses with programs.
            for program_code, _, _, _, department in programs:
                for index, course_id in enumerate(
                    course_ids_by_department[department]
                ):
                    db.execute(
                        """
                        INSERT OR IGNORE INTO program_courses
                        (program_id, course_id, course_type, recommended_term)
                        VALUES (?, ?, ?, ?)
                        """,
                        (
                            program_ids[program_code],
                            course_id,
                            "general" if index >= 10 else "core",
                            (index % 8) + 1,
                        ),
                    )

            # Use an existing registration term or create a demo term.
            term = db.execute(
                """
                SELECT id FROM academic_terms
                WHERE status IN ('registration_open', 'in_progress')
                ORDER BY id DESC LIMIT 1
                """
            ).fetchone()

            if term:
                term_id = term[0]
            else:
                db.execute(
                    """
                    INSERT OR IGNORE INTO academic_terms
                    (code, title_fa, title_en, starts_on, ends_on, status)
                    VALUES (
                        'DEMO-1405-1',
                        'نیم‌سال نمونه ۱۴۰۵',
                        'Demo Semester 2026',
                        '2026-09-23',
                        '2027-01-20',
                        'registration_open'
                    )
                    """
                )
                term_id = get_id(
                    db, "academic_terms", "code", "DEMO-1405-1"
                )

            # Create one section for each generated course.
            section_ids_by_department = {
                code: [] for code, _, _ in departments
            }

            for department, _, _ in departments:
                instructors = instructor_ids_by_department[department]

                for index, course_id in enumerate(
                    course_ids_by_department[department]
                ):
                    section_code = "D1"

                    db.execute(
                        """
                        INSERT OR IGNORE INTO course_sections
                        (course_id, term_id, instructor_id, section_code,
                         capacity, delivery_mode, location, status)
                        VALUES (?, ?, ?, ?, 150, 'in_person', ?, 'open')
                        """,
                        (
                            course_id,
                            term_id,
                            instructors[index % len(instructors)],
                            section_code,
                            f"ساختمان {department} - کلاس {index + 1}",
                        ),
                    )

                    section = db.execute(
                        """
                        SELECT id FROM course_sections
                        WHERE course_id = ? AND term_id = ? AND section_code = ?
                        """,
                        (course_id, term_id, section_code),
                    ).fetchone()

                    section_ids_by_department[department].append(section[0])

            # Give every generated student three sample enrollments.
            for department, student_ids in student_ids_by_department.items():
                sections = section_ids_by_department[department][:3]

                for student_id in student_ids:
                    for section_id in sections:
                        db.execute(
                            """
                            INSERT OR IGNORE INTO enrollments
                            (student_id, section_id, status)
                            VALUES (?, ?, 'enrolled')
                            """,
                            (student_id, section_id),
                        )

        print("\nDemo data generated successfully.")
        print("New login accounts:")
        print("  Students: demo.student001@unicore.local ... demo.student120@unicore.local")
        print("  Instructors: demo.instructor01@unicore.local ... demo.instructor20@unicore.local")
        print(f"  Shared demo password: {DEMO_PASSWORD}")
        print("\nCurrent database totals:")

        for table in (
            "departments", "programs", "instructors",
            "students", "courses", "course_sections", "enrollments",
        ):
            count = db.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]
            print(f"  {table}: {count}")

    finally:
        db.close()


if __name__ == "__main__":
    main()
