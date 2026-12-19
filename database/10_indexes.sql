-- Secondary indexes added after the large dataset is loaded so EXPLAIN
-- evidence can show TABLE ACCESS (Seq Scan) versus Index Scan.

CREATE INDEX IF NOT EXISTS idx_student_last_name ON student (last_name);
CREATE INDEX IF NOT EXISTS idx_student_class_id  ON student (class_id);
CREATE INDEX IF NOT EXISTS idx_student_campus    ON student (campus_id);
CREATE INDEX IF NOT EXISTS idx_attendance_date   ON attendance (att_date);
CREATE INDEX IF NOT EXISTS idx_attendance_student_course ON attendance (student_id, course_id);
CREATE INDEX IF NOT EXISTS idx_fee_due_date      ON fee (due_date);
CREATE INDEX IF NOT EXISTS idx_fee_status        ON fee (status);
CREATE INDEX IF NOT EXISTS idx_result_student    ON result (student_id);

ANALYZE student;
ANALYZE attendance;
ANALYZE fee;
ANALYZE result;
