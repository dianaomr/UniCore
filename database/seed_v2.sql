-- UniCore demo seed v2
-- Run ONCE after schema.sql and the original seed.sql.
-- Demo password for all demo accounts: UniCoreDemo123!
-- Password hashes use: pbkdf2_sha256$iterations$salt$base64_digest
-- Backend must verify this format with PBKDF2-HMAC-SHA256 before demo login is enabled.
PRAGMA foreign_keys = ON;

INSERT OR IGNORE INTO roles (code, title_fa, title_en) VALUES
('admin', 'مدیر سامانه', 'Administrator'),
('student', 'دانشجو', 'Student'),
('instructor', 'استاد', 'Instructor'),
('department_manager', 'مدیر گروه', 'Department Manager');

INSERT OR IGNORE INTO departments (code, name_fa, name_en)
VALUES ('CS', 'مهندسی کامپیوتر', 'Computer Science');

INSERT OR IGNORE INTO programs
(department_id, code, name_fa, name_en, degree_level, total_credits)
SELECT id, 'CS-BSC', 'مهندسی کامپیوتر', 'Computer Engineering', 'bachelor', 140
FROM departments WHERE code = 'CS';

INSERT OR IGNORE INTO academic_terms
(code, title_fa, title_en, starts_on, ends_on, status)
VALUES ('1405-1', 'نیم‌سال اول ۱۴۰۵', 'Fall 2026', '2026-09-23', '2027-01-20', 'registration_open');


INSERT OR IGNORE INTO users (email, password_hash, full_name, phone, preferred_locale, is_active) VALUES ('admin@unicore.local', 'pbkdf2_sha256$260000$admin-salt-01$GhuHxhrafzZQeb8IVUBy+4sSdr1rZRQw+DOl+6u6DPc=', 'مدیر سامانه', '09120000001', 'fa', 1);
INSERT OR IGNORE INTO users (email, password_hash, full_name, phone, preferred_locale, is_active) VALUES ('manager@unicore.local', 'pbkdf2_sha256$260000$manager-salt-02$utQ9eLsJl4JKkPmw9aWqZQo3V9pD7Bv3kE/8yVV03gw=', 'مدیر گروه کامپیوتر', '09120000002', 'fa', 1);
INSERT OR IGNORE INTO users (email, password_hash, full_name, phone, preferred_locale, is_active) VALUES ('sara.ahmadi@unicore.local', 'pbkdf2_sha256$260000$instructor-salt-03$gWMbrvfihVTjNH14aKNuEDiFGJHo/pNHIzzfJcTLIXU=', 'سارا احمدی', '09120000003', 'fa', 1);
INSERT OR IGNORE INTO users (email, password_hash, full_name, phone, preferred_locale, is_active) VALUES ('ali.mohammadi@unicore.local', 'pbkdf2_sha256$260000$instructor-salt-04$xV6kB8sgt3q4qxqRGme4PoGXyZTWHDKpKpmk2nIUyiU=', 'علی محمدی', '09120000004', 'fa', 1);
INSERT OR IGNORE INTO users (email, password_hash, full_name, phone, preferred_locale, is_active) VALUES ('nima.karimi@unicore.local', 'pbkdf2_sha256$260000$student-salt-05$HEnCQcgENH+LBwUSli8gjeQARuSU9aWaXbZIz7rx2jY=', 'نیما کریمی', '09120000005', 'fa', 1);
INSERT OR IGNORE INTO users (email, password_hash, full_name, phone, preferred_locale, is_active) VALUES ('parisa.rezaei@unicore.local', 'pbkdf2_sha256$260000$student-salt-06$rR6u/ND+xwS2yCupWYzdU8qltoAs/Z1crfXwiTgVzYE=', 'پریسا رضایی', '09120000006', 'fa', 1);
INSERT OR IGNORE INTO users (email, password_hash, full_name, phone, preferred_locale, is_active) VALUES ('amir.hosseini@unicore.local', 'pbkdf2_sha256$260000$student-salt-07$IaYAyxXXxqFfHI2+4U0W0JGIXJBv0va/Wz26NcUVRD8=', 'امیر حسینی', '09120000007', 'fa', 1);
INSERT OR IGNORE INTO users (email, password_hash, full_name, phone, preferred_locale, is_active) VALUES ('nazanin.moradi@unicore.local', 'pbkdf2_sha256$260000$student-salt-08$XycloMonHJg7CgmjTNgUb7ph8Vpp7SXMqECSobkbmdg=', 'نازنین مرادی', '09120000008', 'fa', 1);
INSERT OR IGNORE INTO users (email, password_hash, full_name, phone, preferred_locale, is_active) VALUES ('armin.jafari@unicore.local', 'pbkdf2_sha256$260000$student-salt-09$jENT6eMw1TT8PCqV2dhjGmGn8wTGbMIzSb8xHBofrUI=', 'آرمین جعفری', '09120000009', 'fa', 1);
INSERT OR IGNORE INTO users (email, password_hash, full_name, phone, preferred_locale, is_active) VALUES ('elham.rahimi@unicore.local', 'pbkdf2_sha256$260000$student-salt-10$is7EDhWMgXJElmWLtdR7mnRJeizu3bzkTvtaIIMPXQI=', 'الهام رحیمی', '09120000010', 'fa', 1);

-- Assign roles to demo users.

INSERT OR IGNORE INTO user_roles (user_id, role_id) SELECT u.id, r.id FROM users u, roles r WHERE u.email = 'admin@unicore.local' AND r.code = 'admin';
INSERT OR IGNORE INTO user_roles (user_id, role_id) SELECT u.id, r.id FROM users u, roles r WHERE u.email = 'manager@unicore.local' AND r.code = 'department_manager';
INSERT OR IGNORE INTO user_roles (user_id, role_id) SELECT u.id, r.id FROM users u, roles r WHERE u.email = 'sara.ahmadi@unicore.local' AND r.code = 'instructor';
INSERT OR IGNORE INTO user_roles (user_id, role_id) SELECT u.id, r.id FROM users u, roles r WHERE u.email = 'ali.mohammadi@unicore.local' AND r.code = 'instructor';
INSERT OR IGNORE INTO user_roles (user_id, role_id) SELECT u.id, r.id FROM users u, roles r WHERE u.email = 'nima.karimi@unicore.local' AND r.code = 'student';
INSERT OR IGNORE INTO user_roles (user_id, role_id) SELECT u.id, r.id FROM users u, roles r WHERE u.email = 'parisa.rezaei@unicore.local' AND r.code = 'student';
INSERT OR IGNORE INTO user_roles (user_id, role_id) SELECT u.id, r.id FROM users u, roles r WHERE u.email = 'amir.hosseini@unicore.local' AND r.code = 'student';
INSERT OR IGNORE INTO user_roles (user_id, role_id) SELECT u.id, r.id FROM users u, roles r WHERE u.email = 'nazanin.moradi@unicore.local' AND r.code = 'student';
INSERT OR IGNORE INTO user_roles (user_id, role_id) SELECT u.id, r.id FROM users u, roles r WHERE u.email = 'armin.jafari@unicore.local' AND r.code = 'student';
INSERT OR IGNORE INTO user_roles (user_id, role_id) SELECT u.id, r.id FROM users u, roles r WHERE u.email = 'elham.rahimi@unicore.local' AND r.code = 'student';

-- Student and instructor profiles.

INSERT OR IGNORE INTO instructors (user_id, department_id, employee_number, academic_rank, hired_at) SELECT u.id, d.id, 'INS-001', 'استادیار', '2020-09-01' FROM users u, departments d WHERE u.email = 'sara.ahmadi@unicore.local' AND d.code = 'CS';
INSERT OR IGNORE INTO instructors (user_id, department_id, employee_number, academic_rank, hired_at) SELECT u.id, d.id, 'INS-002', 'دانشیار', '2020-09-01' FROM users u, departments d WHERE u.email = 'ali.mohammadi@unicore.local' AND d.code = 'CS';
INSERT OR IGNORE INTO students (user_id, program_id, student_number, entry_year, status) SELECT u.id, p.id, '4011001', 2025, 'active' FROM users u, programs p WHERE u.email = 'nima.karimi@unicore.local' AND p.code = 'CS-BSC';
INSERT OR IGNORE INTO students (user_id, program_id, student_number, entry_year, status) SELECT u.id, p.id, '4011002', 2025, 'active' FROM users u, programs p WHERE u.email = 'parisa.rezaei@unicore.local' AND p.code = 'CS-BSC';
INSERT OR IGNORE INTO students (user_id, program_id, student_number, entry_year, status) SELECT u.id, p.id, '4011003', 2025, 'active' FROM users u, programs p WHERE u.email = 'amir.hosseini@unicore.local' AND p.code = 'CS-BSC';
INSERT OR IGNORE INTO students (user_id, program_id, student_number, entry_year, status) SELECT u.id, p.id, '4011004', 2025, 'active' FROM users u, programs p WHERE u.email = 'nazanin.moradi@unicore.local' AND p.code = 'CS-BSC';
INSERT OR IGNORE INTO students (user_id, program_id, student_number, entry_year, status) SELECT u.id, p.id, '4011005', 2025, 'active' FROM users u, programs p WHERE u.email = 'armin.jafari@unicore.local' AND p.code = 'CS-BSC';
INSERT OR IGNORE INTO students (user_id, program_id, student_number, entry_year, status) SELECT u.id, p.id, '4011006', 2025, 'active' FROM users u, programs p WHERE u.email = 'elham.rahimi@unicore.local' AND p.code = 'CS-BSC';

-- Course catalog (CS101 and CS201 are already present in the original seed).
INSERT OR IGNORE INTO courses
(department_id, course_code, title_fa, title_en, credits, pass_mark, description_fa, description_en)
SELECT id, 'CS202', 'پایگاه داده‌ها', 'Database Systems', 3, 50, 'مفاهیم پایگاه داده و SQL', 'Database concepts and SQL'
FROM departments WHERE code = 'CS';
INSERT OR IGNORE INTO courses
(department_id, course_code, title_fa, title_en, credits, pass_mark, description_fa, description_en)
SELECT id, 'CS301', 'الگوریتم‌ها', 'Algorithms', 3, 50, 'طراحی و تحلیل الگوریتم‌ها', 'Design and analysis of algorithms'
FROM departments WHERE code = 'CS';
INSERT OR IGNORE INTO courses
(department_id, course_code, title_fa, title_en, credits, pass_mark, description_fa, description_en)
SELECT id, 'CS302', 'مهندسی نرم‌افزار', 'Software Engineering', 3, 50, 'فرایندها و روش‌های توسعه نرم‌افزار', 'Software development processes and methods'
FROM departments WHERE code = 'CS';
INSERT OR IGNORE INTO courses
(department_id, course_code, title_fa, title_en, credits, pass_mark, description_fa, description_en)
SELECT id, 'CS303', 'هوش مصنوعی', 'Artificial Intelligence', 3, 50, 'مبانی جست‌وجو و یادگیری ماشین', 'Search and machine learning foundations'
FROM departments WHERE code = 'CS';
INSERT OR IGNORE INTO courses
(department_id, course_code, title_fa, title_en, credits, pass_mark, description_fa, description_en)
SELECT id, 'CS304', 'شبکه‌های کامپیوتری', 'Computer Networks', 3, 50, 'مفاهیم شبکه و پروتکل‌ها', 'Networking concepts and protocols'
FROM departments WHERE code = 'CS';
INSERT OR IGNORE INTO courses
(department_id, course_code, title_fa, title_en, credits, pass_mark, description_fa, description_en)
SELECT id, 'MATH101', 'ریاضی عمومی', 'General Mathematics', 3, 50, 'مباحث پایه ریاضی دانشگاهی', 'University mathematics fundamentals'
FROM departments WHERE code = 'CS';
INSERT OR IGNORE INTO courses
(department_id, course_code, title_fa, title_en, credits, pass_mark, description_fa, description_en)
SELECT id, 'GEN101', 'زبان انگلیسی عمومی', 'General English', 2, 50, 'مهارت‌های زبان انگلیسی', 'General English skills'
FROM departments WHERE code = 'CS';

-- Curriculum mapping.
INSERT OR IGNORE INTO program_courses (program_id, course_id, course_type, recommended_term)
SELECT p.id, c.id, 'core',
       CASE c.course_code WHEN 'CS101' THEN 1 WHEN 'MATH101' THEN 1 WHEN 'GEN101' THEN 1
            WHEN 'CS201' THEN 2 WHEN 'CS202' THEN 3 WHEN 'CS301' THEN 3
            ELSE 4 END
FROM programs p JOIN courses c ON c.course_code IN
('CS101','CS201','CS202','CS301','CS302','CS303','CS304','MATH101','GEN101')
WHERE p.code = 'CS-BSC';

INSERT OR IGNORE INTO course_prerequisites (course_id, prerequisite_course_id)
SELECT c.id, p.id FROM courses c JOIN courses p ON p.course_code = 'CS201'
WHERE c.course_code = 'CS301';
INSERT OR IGNORE INTO course_prerequisites (course_id, prerequisite_course_id)
SELECT c.id, p.id FROM courses c JOIN courses p ON p.course_code = 'CS101'
WHERE c.course_code = 'CS202';

-- Course sections for the current demo term.
INSERT OR IGNORE INTO course_sections
(course_id, term_id, instructor_id, section_code, capacity, delivery_mode, location, status)
SELECT c.id, t.id, i.id, '01', 30, 'in_person', 'ساختمان مهندسی - کلاس ۱۰۱', 'open'
FROM courses c, academic_terms t, instructors i, users u
WHERE c.course_code = 'CS101' AND t.code = '1405-1'
  AND i.user_id = u.id AND u.email = 'sara.ahmadi@unicore.local';
INSERT OR IGNORE INTO course_sections
(course_id, term_id, instructor_id, section_code, capacity, delivery_mode, location, status)
SELECT c.id, t.id, i.id, '01', 25, 'in_person', 'ساختمان مهندسی - کلاس ۲۰۲', 'open'
FROM courses c, academic_terms t, instructors i, users u
WHERE c.course_code = 'CS201' AND t.code = '1405-1'
  AND i.user_id = u.id AND u.email = 'ali.mohammadi@unicore.local';
INSERT OR IGNORE INTO course_sections
(course_id, term_id, instructor_id, section_code, capacity, delivery_mode, location, status)
SELECT c.id, t.id, i.id, '01', 25, 'hybrid', 'آزمایشگاه کامپیوتر ۲', 'open'
FROM courses c, academic_terms t, instructors i, users u
WHERE c.course_code = 'CS202' AND t.code = '1405-1'
  AND i.user_id = u.id AND u.email = 'sara.ahmadi@unicore.local';
INSERT OR IGNORE INTO course_sections
(course_id, term_id, instructor_id, section_code, capacity, delivery_mode, location, status)
SELECT c.id, t.id, i.id, '01', 40, 'online', 'کلاس آنلاین', 'open'
FROM courses c, academic_terms t, instructors i, users u
WHERE c.course_code = 'MATH101' AND t.code = '1405-1'
  AND i.user_id = u.id AND u.email = 'ali.mohammadi@unicore.local';

-- Weekly timetable: 1=Monday ... 7=Sunday.
INSERT OR IGNORE INTO section_meetings (section_id, day_of_week, starts_at, ends_at, room)
SELECT s.id, 1, '08:00', '10:00', '۱۰۱' FROM course_sections s JOIN courses c ON c.id=s.course_id
JOIN academic_terms t ON t.id=s.term_id WHERE c.course_code='CS101' AND t.code='1405-1' AND s.section_code='01';
INSERT OR IGNORE INTO section_meetings (section_id, day_of_week, starts_at, ends_at, room)
SELECT s.id, 3, '08:00', '10:00', '۱۰۱' FROM course_sections s JOIN courses c ON c.id=s.course_id
JOIN academic_terms t ON t.id=s.term_id WHERE c.course_code='CS101' AND t.code='1405-1' AND s.section_code='01';
INSERT OR IGNORE INTO section_meetings (section_id, day_of_week, starts_at, ends_at, room)
SELECT s.id, 2, '10:00', '12:00', '۲۰۲' FROM course_sections s JOIN courses c ON c.id=s.course_id
JOIN academic_terms t ON t.id=s.term_id WHERE c.course_code='CS201' AND t.code='1405-1' AND s.section_code='01';
INSERT OR IGNORE INTO section_meetings (section_id, day_of_week, starts_at, ends_at, room)
SELECT s.id, 4, '10:00', '12:00', '۲۰۲' FROM course_sections s JOIN courses c ON c.id=s.course_id
JOIN academic_terms t ON t.id=s.term_id WHERE c.course_code='CS201' AND t.code='1405-1' AND s.section_code='01';
INSERT OR IGNORE INTO section_meetings (section_id, day_of_week, starts_at, ends_at, room)
SELECT s.id, 5, '13:00', '15:00', 'آنلاین' FROM course_sections s JOIN courses c ON c.id=s.course_id
JOIN academic_terms t ON t.id=s.term_id WHERE c.course_code='MATH101' AND t.code='1405-1' AND s.section_code='01';

-- Sample enrollments (six students across the available sections).
INSERT OR IGNORE INTO enrollments (student_id, section_id, status)
SELECT st.id, sec.id, 'enrolled'
FROM students st JOIN users u ON u.id=st.user_id
JOIN course_sections sec ON sec.course_id=(SELECT id FROM courses WHERE course_code='CS101')
WHERE u.email IN ('nima.karimi@unicore.local','parisa.rezaei@unicore.local','amir.hosseini@unicore.local','nazanin.moradi@unicore.local','armin.jafari@unicore.local','elham.rahimi@unicore.local')
AND sec.term_id=(SELECT id FROM academic_terms WHERE code='1405-1');
INSERT OR IGNORE INTO enrollments (student_id, section_id, status)
SELECT st.id, sec.id, 'enrolled'
FROM students st JOIN users u ON u.id=st.user_id
JOIN course_sections sec ON sec.course_id=(SELECT id FROM courses WHERE course_code='CS201')
WHERE u.email IN ('nima.karimi@unicore.local','parisa.rezaei@unicore.local','amir.hosseini@unicore.local')
AND sec.term_id=(SELECT id FROM academic_terms WHERE code='1405-1');
INSERT OR IGNORE INTO enrollments (student_id, section_id, status)
SELECT st.id, sec.id, 'enrolled'
FROM students st JOIN users u ON u.id=st.user_id
JOIN course_sections sec ON sec.course_id=(SELECT id FROM courses WHERE course_code='MATH101')
WHERE u.email IN ('nima.karimi@unicore.local','parisa.rezaei@unicore.local','nazanin.moradi@unicore.local')
AND sec.term_id=(SELECT id FROM academic_terms WHERE code='1405-1');

-- Assessments for the first programming class.
INSERT OR IGNORE INTO assessments (section_id, title, assessment_type, weight_percent, max_score, due_at)
SELECT s.id, 'تمرین اول', 'assignment', 20, 100, '2026-10-15'
FROM course_sections s JOIN courses c ON c.id=s.course_id
JOIN academic_terms t ON t.id=s.term_id WHERE c.course_code='CS101' AND t.code='1405-1';
INSERT OR IGNORE INTO assessments (section_id, title, assessment_type, weight_percent, max_score, due_at)
SELECT s.id, 'میان‌ترم', 'midterm', 30, 100, '2026-11-20'
FROM course_sections s JOIN courses c ON c.id=s.course_id
JOIN academic_terms t ON t.id=s.term_id WHERE c.course_code='CS101' AND t.code='1405-1';
INSERT OR IGNORE INTO assessments (section_id, title, assessment_type, weight_percent, max_score, due_at)
SELECT s.id, 'پروژه پایانی', 'project', 50, 100, '2027-01-10'
FROM course_sections s JOIN courses c ON c.id=s.course_id
JOIN academic_terms t ON t.id=s.term_id WHERE c.course_code='CS101' AND t.code='1405-1';

-- Grade sample records for the first two assessments.
INSERT OR IGNORE INTO grades (enrollment_id, assessment_id, section_id, score, feedback)
SELECT e.id, a.id, e.section_id, 88, 'عملکرد خوب'
FROM enrollments e JOIN students st ON st.id=e.student_id
JOIN users u ON u.id=st.user_id
JOIN course_sections s ON s.id=e.section_id
JOIN courses c ON c.id=s.course_id
JOIN assessments a ON a.section_id=s.id AND a.title='تمرین اول'
WHERE c.course_code='CS101' AND u.email='nima.karimi@unicore.local';
INSERT OR IGNORE INTO grades (enrollment_id, assessment_id, section_id, score, feedback)
SELECT e.id, a.id, e.section_id, 76, 'نیاز به تمرین بیشتر'
FROM enrollments e JOIN students st ON st.id=e.student_id
JOIN users u ON u.id=st.user_id
JOIN course_sections s ON s.id=e.section_id
JOIN courses c ON c.id=s.course_id
JOIN assessments a ON a.section_id=s.id AND a.title='میان‌ترم'
WHERE c.course_code='CS101' AND u.email='nima.karimi@unicore.local';

-- Attendance sessions and sample attendance records.
INSERT OR IGNORE INTO attendance_sessions (section_id, session_date, topic)
SELECT s.id, '2026-10-05', 'آشنایی با محیط برنامه‌نویسی'
FROM course_sections s JOIN courses c ON c.id=s.course_id
JOIN academic_terms t ON t.id=s.term_id WHERE c.course_code='CS101' AND t.code='1405-1';
INSERT OR IGNORE INTO attendance_sessions (section_id, session_date, topic)
SELECT s.id, '2026-10-07', 'متغیرها و انواع داده'
FROM course_sections s JOIN courses c ON c.id=s.course_id
JOIN academic_terms t ON t.id=s.term_id WHERE c.course_code='CS101' AND t.code='1405-1';

INSERT OR IGNORE INTO attendance_records (session_id, student_id, status, note)
SELECT a.id, st.id, 'present', NULL
FROM attendance_sessions a JOIN course_sections s ON s.id=a.section_id
JOIN courses c ON c.id=s.course_id
JOIN enrollments e ON e.section_id=s.id
JOIN students st ON st.id=e.student_id
WHERE c.course_code='CS101' AND a.session_date='2026-10-05' AND e.status='enrolled';
INSERT OR IGNORE INTO attendance_records (session_id, student_id, status, note)
SELECT a.id, st.id,
       CASE WHEN u.email='parisa.rezaei@unicore.local' THEN 'late' ELSE 'present' END,
       CASE WHEN u.email='parisa.rezaei@unicore.local' THEN '۱۰ دقیقه تأخیر' ELSE NULL END
FROM attendance_sessions a JOIN course_sections s ON s.id=a.section_id
JOIN courses c ON c.id=s.course_id
JOIN enrollments e ON e.section_id=s.id
JOIN students st ON st.id=e.student_id
JOIN users u ON u.id=st.user_id
WHERE c.course_code='CS101' AND a.session_date='2026-10-07' AND e.status='enrolled';

-- One pending request and audit events for realistic dashboard data.
INSERT OR IGNORE INTO enrollment_requests (student_id, section_id, request_type, reason, status)
SELECT st.id, sec.id, 'add', 'درخواست ثبت‌نام در درس پایگاه داده', 'pending'
FROM students st JOIN users u ON u.id=st.user_id
JOIN course_sections sec ON sec.course_id=(SELECT id FROM courses WHERE course_code='CS202')
WHERE u.email='elham.rahimi@unicore.local'
AND sec.term_id=(SELECT id FROM academic_terms WHERE code='1405-1');

INSERT INTO audit_logs (actor_user_id, action, entity_type, entity_id, details)
SELECT u.id, 'seed_demo_data', 'database', NULL, '{"source":"seed_v2"}'
FROM users u WHERE u.email='admin@unicore.local'
AND NOT EXISTS (SELECT 1 FROM audit_logs WHERE action='seed_demo_data' AND details='{"source":"seed_v2"}');


-- Assign the Computer Science department to its manager.
UPDATE departments
SET manager_user_id = (
    SELECT id
    FROM users
    WHERE email = 'manager@unicore.local'
)
WHERE code = 'CS';
