CREATE OR REPLACE VIEW vw_student_attendance_summary AS
SELECT
    s.student_id,
    s.first_name,
    s.last_name,
    c.class_name,
    c.section,
    s.campus_id,
    COUNT(a.attendance_id) AS total_days,
    SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) AS present_days,
    SUM(CASE WHEN a.status = 'Absent'  THEN 1 ELSE 0 END) AS absent_days,
    SUM(CASE WHEN a.status = 'Late'    THEN 1 ELSE 0 END) AS late_days,
    SUM(CASE WHEN a.status = 'Leave'   THEN 1 ELSE 0 END) AS leave_days,
    fn_attendance_percentage(s.student_id) AS attendance_pct
FROM student s
JOIN class c ON c.class_id = s.class_id
LEFT JOIN attendance a ON a.student_id = s.student_id
GROUP BY s.student_id, s.first_name, s.last_name, c.class_name, c.section, s.campus_id;

CREATE OR REPLACE VIEW vw_fee_status AS
SELECT
    f.fee_id,
    s.student_id,
    s.first_name,
    s.last_name,
    c.class_name,
    f.fee_title,
    f.amount_due,
    COALESCE(SUM(p.amount_paid), 0) AS total_paid,
    f.amount_due - COALESCE(SUM(p.amount_paid), 0) AS balance,
    f.due_date,
    f.status,
    s.campus_id
FROM fee f
JOIN student s ON s.student_id = f.student_id
JOIN class c ON c.class_id = s.class_id
LEFT JOIN payment p ON p.fee_id = f.fee_id
GROUP BY f.fee_id, s.student_id, s.first_name, s.last_name, c.class_name,
         f.fee_title, f.amount_due, f.due_date, f.status, s.campus_id;

CREATE OR REPLACE VIEW vw_student_result_summary AS
SELECT
    s.student_id,
    s.first_name || ' ' || s.last_name AS student_name,
    cl.class_name,
    co.course_name,
    et.type_name AS evaluation_type,
    e.title,
    r.obtained_marks,
    e.total_marks,
    ROUND(100.0 * r.obtained_marks / e.total_marks, 2) AS percentage,
    fn_grade(100.0 * r.obtained_marks / e.total_marks) AS grade,
    e.eval_date,
    s.campus_id
FROM result r
JOIN student s ON s.student_id = r.student_id
JOIN class cl ON cl.class_id = s.class_id
JOIN evaluation e ON e.evaluation_id = r.evaluation_id
JOIN evaluation_type et ON et.type_id = e.type_id
JOIN course co ON co.course_id = e.course_id;
