-- Small, realistic seed used by the web application and unit tests.
-- Admin password is Admin@123 (Werkzeug scrypt hash).

INSERT INTO campus (campus_id, campus_name, city) VALUES
    ('KHI', 'Karachi Campus', 'Karachi'),
    ('LHR', 'Lahore Campus',  'Lahore');

INSERT INTO admin_user (username, password_hash, full_name, role_name) VALUES
    ('admin',
     'scrypt:32768:8:1$Unoch8hm8WmsrcvU$d292ccb9af8225d3f7a9d6deb14cd52c3f0608dcc856ff08eac493368e88762e8857929470517a4ca0ab29ced1275e9f5e96c8def7b21e209428ba21b341ec98',
     'System Administrator',
     'ADMIN'),
    ('viewer',
     'scrypt:32768:8:1$Unoch8hm8WmsrcvU$d292ccb9af8225d3f7a9d6deb14cd52c3f0608dcc856ff08eac493368e88762e8857929470517a4ca0ab29ced1275e9f5e96c8def7b21e209428ba21b341ec98',
     'Read Only Clerk',
     'READONLY');

INSERT INTO academic_year (year_name, start_date, end_date) VALUES
    ('2024-2025', DATE '2024-08-01', DATE '2025-06-30'),
    ('2025-2026', DATE '2025-08-01', DATE '2026-06-30');

INSERT INTO class (class_name, section, year_id, campus_id) VALUES
    ('Grade 10', 'A', 2, 'KHI'),
    ('Grade 10', 'B', 2, 'KHI'),
    ('Grade 11', 'A', 2, 'LHR'),
    ('Grade 11', 'B', 2, 'LHR');

INSERT INTO student (
    first_name, last_name, gender, date_of_birth, guardian_name, contact_no,
    email, address, admission_date, class_id, campus_id
) VALUES
    ('Ali',    'Khan',   'Male',   DATE '2010-05-15', 'Imran Khan',   '03001234001', 'ali.khan@school.edu',    'Gulshan, Karachi', DATE '2025-08-10', 1, 'KHI'),
    ('Sara',   'Ahmed',  'Female', DATE '2010-08-22', 'Nadia Ahmed',  '03001234002', 'sara.ahmed@school.edu',  'PECHS, Karachi',   DATE '2025-08-10', 1, 'KHI'),
    ('Hassan', 'Raza',   'Male',   DATE '2009-11-10', 'Tariq Raza',   '03001234003', 'hassan.raza@school.edu', 'Model Town, Lahore', DATE '2025-08-12', 3, 'LHR'),
    ('Aisha',  'Naseer', 'Female', DATE '2009-03-03', 'Farah Naseer', '03001234004', 'aisha.naseer@school.edu','DHA, Lahore',      DATE '2025-08-12', 3, 'LHR');

INSERT INTO course (course_name, course_code, class_id) VALUES
    ('Mathematics', 'MTH-10A', 1),
    ('English',     'ENG-10A', 1),
    ('Science',     'SCI-10A', 1),
    ('Mathematics', 'MTH-11A', 3),
    ('English',     'ENG-11A', 3),
    ('Physics',     'PHY-11A', 3);

INSERT INTO evaluation_type (type_name, weightage) VALUES
    ('Quiz',       10),
    ('Assignment', 20),
    ('Midterm',    30),
    ('Final Exam', 40);

INSERT INTO evaluation (course_id, type_id, title, total_marks, eval_date) VALUES
    (1, 1, 'Math Quiz 1',        10, DATE '2025-09-15'),
    (1, 3, 'Math Midterm',       50, DATE '2025-11-10'),
    (2, 2, 'English Essay',      20, DATE '2025-10-01'),
    (4, 1, 'Grade 11 Math Quiz', 10, DATE '2025-09-20'),
    (6, 4, 'Physics Final',      50, DATE '2026-04-05');

INSERT INTO attendance (student_id, course_id, att_date, status) VALUES
    (1, 1, DATE '2025-09-01', 'Present'),
    (2, 1, DATE '2025-09-01', 'Absent'),
    (1, 1, DATE '2025-09-02', 'Present'),
    (2, 1, DATE '2025-09-02', 'Late'),
    (3, 4, DATE '2025-09-01', 'Present'),
    (4, 4, DATE '2025-09-01', 'Leave');

INSERT INTO result (evaluation_id, student_id, obtained_marks) VALUES
    (1, 1, 9),
    (1, 2, 7),
    (2, 1, 42),
    (2, 2, 38),
    (3, 1, 18),
    (3, 2, 16),
    (4, 3, 9),
    (4, 4, 10);

INSERT INTO fee (student_id, year_id, fee_title, amount_due, due_date, status) VALUES
    (1, 2, 'Term 1 Tuition', 10000.00, DATE '2025-09-10', 'Paid'),
    (2, 2, 'Term 1 Tuition', 10000.00, DATE '2025-09-10', 'Partial'),
    (3, 2, 'Term 1 Tuition', 12000.00, DATE '2025-09-10', 'Paid'),
    (4, 2, 'Term 1 Tuition', 12000.00, DATE '2025-09-10', 'Unpaid');

INSERT INTO payment (fee_id, amount_paid, payment_date, method) VALUES
    (1, 10000.00, DATE '2025-09-01', 'Bank'),
    (2,  5000.00, DATE '2025-09-05', 'Cash'),
    (3, 12000.00, DATE '2025-09-02', 'Online');
