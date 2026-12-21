-- UniCore: University Management System
-- Database: SQLite 3.35+
-- Run with: sqlite3 unicore.db < schema.sql

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;
PRAGMA busy_timeout = 5000;


-- 1) Authentication and authorization
CREATE TABLE IF NOT EXISTS users (
    id              INTEGER PRIMARY KEY,
    email           TEXT NOT NULL COLLATE NOCASE UNIQUE,
    password_hash   TEXT NOT NULL,
    full_name       TEXT NOT NULL,
    phone           TEXT,
    preferred_locale TEXT NOT NULL DEFAULT 'fa'
                    CHECK (preferred_locale IN ('fa', 'en')),
    is_active       INTEGER NOT NULL DEFAULT 1
                    CHECK (is_active IN (0, 1)),
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS roles (
    id          INTEGER PRIMARY KEY,
    code        TEXT NOT NULL UNIQUE,
    title_fa    TEXT NOT NULL,
    title_en    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS user_roles (
    user_id INTEGER NOT NULL,
    role_id INTEGER NOT NULL,
    PRIMARY KEY (user_id, role_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE RESTRICT
);

-- 2) Academic organization

CREATE TABLE IF NOT EXISTS departments (
    id                  INTEGER PRIMARY KEY,
    parent_department_id INTEGER,
    manager_user_id     INTEGER UNIQUE,
    code                TEXT NOT NULL UNIQUE,
    name_fa             TEXT NOT NULL,
    name_en             TEXT NOT NULL,

    FOREIGN KEY (parent_department_id)
        REFERENCES departments(id) ON DELETE RESTRICT,

    FOREIGN KEY (manager_user_id)
        REFERENCES users(id) ON DELETE RESTRICT
);


CREATE TABLE IF NOT EXISTS programs (
    id              INTEGER PRIMARY KEY,
    department_id   INTEGER NOT NULL,
    code            TEXT NOT NULL UNIQUE,
    name_fa         TEXT NOT NULL,
    name_en         TEXT NOT NULL,
    degree_level    TEXT NOT NULL
                    CHECK (degree_level IN ('associate', 'bachelor', 'master', 'phd')),
    total_credits   INTEGER NOT NULL CHECK (total_credits > 0),
    is_active       INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS students (
    id              INTEGER PRIMARY KEY,
    user_id         INTEGER NOT NULL UNIQUE,
    program_id      INTEGER NOT NULL,
    student_number  TEXT NOT NULL UNIQUE,
    entry_year      INTEGER NOT NULL CHECK (entry_year BETWEEN 1900 AND 2200),
    status          TEXT NOT NULL DEFAULT 'active'
                    CHECK (status IN ('active', 'suspended', 'graduated', 'withdrawn')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE RESTRICT,
    FOREIGN KEY (program_id) REFERENCES programs(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS instructors (
    id              INTEGER PRIMARY KEY,
    user_id         INTEGER NOT NULL UNIQUE,
    department_id   INTEGER NOT NULL,
    employee_number TEXT NOT NULL UNIQUE,
    academic_rank   TEXT,
    hired_at        TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE RESTRICT,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE RESTRICT
);

-- 3) Curriculum and courses
CREATE TABLE IF NOT EXISTS courses (
    id              INTEGER PRIMARY KEY,
    department_id   INTEGER NOT NULL,
    course_code     TEXT NOT NULL UNIQUE,
    title_fa        TEXT NOT NULL,
    title_en        TEXT NOT NULL,
    credits         INTEGER NOT NULL CHECK (credits BETWEEN 1 AND 8),
    pass_mark       REAL NOT NULL DEFAULT 50 CHECK (pass_mark BETWEEN 0 AND 100),
    description_fa  TEXT,
    description_en  TEXT,
    is_active       INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS program_courses (
    program_id  INTEGER NOT NULL,
    course_id   INTEGER NOT NULL,
    course_type TEXT NOT NULL
                CHECK (course_type IN ('core', 'elective', 'general')),
    recommended_term INTEGER CHECK (recommended_term BETWEEN 1 AND 20),
    PRIMARY KEY (program_id, course_id),
    FOREIGN KEY (program_id) REFERENCES programs(id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS course_prerequisites (
    course_id               INTEGER NOT NULL,
    prerequisite_course_id  INTEGER NOT NULL,
    PRIMARY KEY (course_id, prerequisite_course_id),
    CHECK (course_id <> prerequisite_course_id),
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    FOREIGN KEY (prerequisite_course_id) REFERENCES courses(id) ON DELETE RESTRICT
);

-- 4) Terms, sections and timetables
CREATE TABLE IF NOT EXISTS academic_terms (
    id          INTEGER PRIMARY KEY,
    code        TEXT NOT NULL UNIQUE,
    title_fa    TEXT NOT NULL,
    title_en    TEXT NOT NULL,
    starts_on   TEXT NOT NULL,
    ends_on     TEXT NOT NULL,
    status      TEXT NOT NULL DEFAULT 'planned'
                CHECK (status IN ('planned', 'registration_open', 'in_progress', 'completed')),
    CHECK (date(starts_on) IS NOT NULL AND date(ends_on) IS NOT NULL),
    CHECK (date(starts_on) <= date(ends_on))
);

CREATE TABLE IF NOT EXISTS course_sections (
    id              INTEGER PRIMARY KEY,
    course_id       INTEGER NOT NULL,
    term_id         INTEGER NOT NULL,
    instructor_id   INTEGER NOT NULL,
    section_code    TEXT NOT NULL,
    capacity        INTEGER NOT NULL CHECK (capacity > 0),
    delivery_mode   TEXT NOT NULL DEFAULT 'in_person'
                    CHECK (delivery_mode IN ('in_person', 'online', 'hybrid')),
    location        TEXT,
    status          TEXT NOT NULL DEFAULT 'open'
                    CHECK (status IN ('open', 'closed', 'cancelled')),
    UNIQUE (course_id, term_id, section_code),
    UNIQUE (id, term_id),
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE RESTRICT,
    FOREIGN KEY (term_id) REFERENCES academic_terms(id) ON DELETE RESTRICT,
    FOREIGN KEY (instructor_id) REFERENCES instructors(id) ON DELETE RESTRICT
);

-- day_of_week: 1=Monday ... 7=Sunday
CREATE TABLE IF NOT EXISTS section_meetings (
    id              INTEGER PRIMARY KEY,
    section_id      INTEGER NOT NULL,
    day_of_week     INTEGER NOT NULL CHECK (day_of_week BETWEEN 1 AND 7),
    starts_at       TEXT NOT NULL,
    ends_at         TEXT NOT NULL,
    room            TEXT,
    CHECK (time(starts_at) IS NOT NULL AND time(ends_at) IS NOT NULL),
    CHECK (time(starts_at) < time(ends_at)),
    FOREIGN KEY (section_id) REFERENCES course_sections(id) ON DELETE CASCADE
);

-- 5) Enrollments and grades
CREATE TABLE IF NOT EXISTS enrollments (
    id              INTEGER PRIMARY KEY,
    student_id      INTEGER NOT NULL,
    section_id      INTEGER NOT NULL,
    enrolled_at     TEXT NOT NULL DEFAULT (datetime('now')),
    status          TEXT NOT NULL DEFAULT 'enrolled'
                    CHECK (status IN ('enrolled', 'dropped', 'completed', 'withdrawn')),
    final_score     REAL CHECK (final_score BETWEEN 0 AND 100),
    letter_grade    TEXT,
    UNIQUE (id, section_id),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE RESTRICT,
    FOREIGN KEY (section_id) REFERENCES course_sections(id) ON DELETE RESTRICT
);

-- A student may re-enroll after dropping, but cannot have two active/completed
-- enrollment rows for the same section.
CREATE UNIQUE INDEX IF NOT EXISTS ux_enrollments_active_student_section
ON enrollments(student_id, section_id)
WHERE status IN ('enrolled', 'completed');

CREATE TABLE IF NOT EXISTS assessments (
    id              INTEGER PRIMARY KEY,
    section_id      INTEGER NOT NULL,
    title           TEXT NOT NULL,
    assessment_type TEXT NOT NULL
                    CHECK (assessment_type IN ('quiz', 'assignment', 'midterm', 'final', 'project', 'other')),
    weight_percent  REAL NOT NULL CHECK (weight_percent > 0 AND weight_percent <= 100),
    max_score       REAL NOT NULL DEFAULT 100 CHECK (max_score > 0),
    due_at          TEXT,
    UNIQUE (id, section_id),
    FOREIGN KEY (section_id) REFERENCES course_sections(id) ON DELETE CASCADE
);

-- One score per assessment per enrollment. section_id plus composite FKs
-- ensure the assessment and enrollment belong to the same section.
CREATE TABLE IF NOT EXISTS grades (
    id              INTEGER PRIMARY KEY,
    enrollment_id   INTEGER NOT NULL,
    assessment_id   INTEGER NOT NULL,
    section_id      INTEGER NOT NULL,
    score           REAL NOT NULL CHECK (score >= 0),
    feedback        TEXT,
    graded_at       TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (enrollment_id, assessment_id),
    FOREIGN KEY (enrollment_id, section_id)
        REFERENCES enrollments(id, section_id) ON DELETE CASCADE,
    FOREIGN KEY (assessment_id, section_id)
        REFERENCES assessments(id, section_id) ON DELETE CASCADE
);

-- 6) Attendance
CREATE TABLE IF NOT EXISTS attendance_sessions (
    id          INTEGER PRIMARY KEY,
    section_id  INTEGER NOT NULL,
    session_date TEXT NOT NULL,
    topic       TEXT,
    UNIQUE (section_id, session_date),
    CHECK (date(session_date) IS NOT NULL),
    FOREIGN KEY (section_id) REFERENCES course_sections(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS attendance_records (
    id          INTEGER PRIMARY KEY,
    session_id  INTEGER NOT NULL,
    student_id  INTEGER NOT NULL,
    status      TEXT NOT NULL
                CHECK (status IN ('present', 'absent', 'late', 'excused')),
    note        TEXT,
    UNIQUE (session_id, student_id),
    FOREIGN KEY (session_id) REFERENCES attendance_sessions(id) ON DELETE CASCADE,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE RESTRICT
);

-- 7) Student requests and audit trail
CREATE TABLE IF NOT EXISTS enrollment_requests (
    id              INTEGER PRIMARY KEY,
    student_id      INTEGER NOT NULL,
    section_id      INTEGER NOT NULL,
    request_type    TEXT NOT NULL CHECK (request_type IN ('add', 'drop', 'override')),
    reason          TEXT,
    status          TEXT NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending', 'approved', 'rejected', 'cancelled')),
    reviewed_by     INTEGER,
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    reviewed_at     TEXT,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE RESTRICT,
    FOREIGN KEY (section_id) REFERENCES course_sections(id) ON DELETE RESTRICT,
    FOREIGN KEY (reviewed_by) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id          INTEGER PRIMARY KEY,
    actor_user_id INTEGER,
    action      TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id   INTEGER,
    details     TEXT, -- JSON text, if structured details are needed
    created_at  TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (actor_user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- 8) Integrity triggers
CREATE TRIGGER IF NOT EXISTS trg_enrollment_capacity_insert
BEFORE INSERT ON enrollments
WHEN NEW.status = 'enrolled'
BEGIN
    SELECT CASE
        WHEN (SELECT COUNT(*) FROM enrollments
              WHERE section_id = NEW.section_id AND status = 'enrolled')
             >= (SELECT capacity FROM course_sections WHERE id = NEW.section_id)
        THEN RAISE(ABORT, 'SECTION_CAPACITY_REACHED')
    END;
END;

CREATE TRIGGER IF NOT EXISTS trg_enrollment_capacity_update
BEFORE UPDATE OF status, section_id ON enrollments
WHEN NEW.status = 'enrolled'
BEGIN
    SELECT CASE
        WHEN (SELECT COUNT(*) FROM enrollments
              WHERE section_id = NEW.section_id
                AND status = 'enrolled'
                AND id <> OLD.id)
             >= (SELECT capacity FROM course_sections WHERE id = NEW.section_id)
        THEN RAISE(ABORT, 'SECTION_CAPACITY_REACHED')
    END;
END;

CREATE TRIGGER IF NOT EXISTS trg_attendance_requires_enrollment
BEFORE INSERT ON attendance_records
BEGIN
    SELECT CASE
        WHEN NOT EXISTS (
            SELECT 1
            FROM attendance_sessions a
            JOIN enrollments e ON e.section_id = a.section_id
            WHERE a.id = NEW.session_id
              AND e.student_id = NEW.student_id
              AND e.status IN ('enrolled', 'completed')
        )
        THEN RAISE(ABORT, 'STUDENT_NOT_ENROLLED_IN_SECTION')
    END;
END;

CREATE TRIGGER IF NOT EXISTS trg_grade_score_within_max
BEFORE INSERT ON grades
BEGIN
    SELECT CASE
        WHEN NEW.score > (
            SELECT max_score FROM assessments WHERE id = NEW.assessment_id
        )
        THEN RAISE(ABORT, 'GRADE_EXCEEDS_MAX_SCORE')
    END;
END;


    CREATE TRIGGER IF NOT EXISTS trg_enrollment_unique_course_title_insert
    BEFORE INSERT ON enrollments
    WHEN NEW.status IN ('enrolled', 'completed')
    BEGIN
        SELECT CASE
            WHEN EXISTS (
                SELECT 1
                FROM enrollments AS e
                JOIN course_sections AS existing_section
                    ON existing_section.id = e.section_id
                JOIN courses AS existing_course
                    ON existing_course.id = existing_section.course_id
                JOIN course_sections AS target_section
                    ON target_section.id = NEW.section_id
                JOIN courses AS target_course
                    ON target_course.id = target_section.course_id
                WHERE e.student_id = NEW.student_id
                  AND e.status IN ('enrolled', 'completed')

                  AND
        REPLACE(
            REPLACE(
                REPLACE(
                    REPLACE(
                        REPLACE(
                            REPLACE(
                                REPLACE(
                                    REPLACE(existing_course.title_fa, 'ي', 'ی'),
                                    'ك', 'ک'
                                ),
                                char(32), ''
                            ),
                            char(160), ''
                        ),
                        char(8204), ''
                    ),
                    char(9), ''
                ),
                char(10), ''
            ),
            char(13), ''
        )
     =
        REPLACE(
            REPLACE(
                REPLACE(
                    REPLACE(
                        REPLACE(
                            REPLACE(
                                REPLACE(
                                    REPLACE(target_course.title_fa, 'ي', 'ی'),
                                    'ك', 'ک'
                                ),
                                char(32), ''
                            ),
                            char(160), ''
                        ),
                        char(8204), ''
                    ),
                    char(9), ''
                ),
                char(10), ''
            ),
            char(13), ''
        )

            )
            THEN RAISE(ABORT, 'DUPLICATE_COURSE_TITLE')
        END;
    END


    CREATE TRIGGER IF NOT EXISTS trg_enrollment_unique_course_title_update
    BEFORE UPDATE OF status, section_id, student_id ON enrollments
    WHEN NEW.status IN ('enrolled', 'completed')
    BEGIN
        SELECT CASE
            WHEN EXISTS (
                SELECT 1
                FROM enrollments AS e
                JOIN course_sections AS existing_section
                    ON existing_section.id = e.section_id
                JOIN courses AS existing_course
                    ON existing_course.id = existing_section.course_id
                JOIN course_sections AS target_section
                    ON target_section.id = NEW.section_id
                JOIN courses AS target_course
                    ON target_course.id = target_section.course_id
                WHERE e.student_id = NEW.student_id
                  AND e.status IN ('enrolled', 'completed')
                  AND e.id <> OLD.id
                  AND
        REPLACE(
            REPLACE(
                REPLACE(
                    REPLACE(
                        REPLACE(
                            REPLACE(
                                REPLACE(
                                    REPLACE(existing_course.title_fa, 'ي', 'ی'),
                                    'ك', 'ک'
                                ),
                                char(32), ''
                            ),
                            char(160), ''
                        ),
                        char(8204), ''
                    ),
                    char(9), ''
                ),
                char(10), ''
            ),
            char(13), ''
        )
     =
        REPLACE(
            REPLACE(
                REPLACE(
                    REPLACE(
                        REPLACE(
                            REPLACE(
                                REPLACE(
                                    REPLACE(target_course.title_fa, 'ي', 'ی'),
                                    'ك', 'ک'
                                ),
                                char(32), ''
                            ),
                            char(160), ''
                        ),
                        char(8204), ''
                    ),
                    char(9), ''
                ),
                char(10), ''
            ),
            char(13), ''
        )

            )
            THEN RAISE(ABORT, 'DUPLICATE_COURSE_TITLE')
        END;
    END


-- 9) Indexes for common lookups and joins
CREATE INDEX IF NOT EXISTS ix_students_program ON students(program_id);
CREATE INDEX IF NOT EXISTS ix_instructors_department ON instructors(department_id);
CREATE INDEX IF NOT EXISTS ix_courses_department ON courses(department_id);
CREATE INDEX IF NOT EXISTS ix_sections_term ON course_sections(term_id);
CREATE INDEX IF NOT EXISTS ix_sections_instructor ON course_sections(instructor_id);
CREATE INDEX IF NOT EXISTS ix_meetings_section_day ON section_meetings(section_id, day_of_week);
CREATE INDEX IF NOT EXISTS ix_enrollments_student_status ON enrollments(student_id, status);
CREATE INDEX IF NOT EXISTS ix_enrollments_section_status ON enrollments(section_id, status);
CREATE INDEX IF NOT EXISTS ix_grades_enrollment ON grades(enrollment_id);
CREATE INDEX IF NOT EXISTS ix_attendance_student ON attendance_records(student_id);
CREATE INDEX IF NOT EXISTS ix_requests_status ON enrollment_requests(status, created_at);
CREATE INDEX IF NOT EXISTS ix_audit_entity ON audit_logs(entity_type, entity_id, created_at);

