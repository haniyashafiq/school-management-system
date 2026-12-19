-- Scalar functions used by views, procedures, and reports.

CREATE OR REPLACE FUNCTION fn_attendance_percentage(p_student_id INTEGER)
RETURNS NUMERIC(5, 2)
LANGUAGE sql
STABLE
AS $$
    SELECT CASE
        WHEN COUNT(*) = 0 THEN 0
        ELSE ROUND(
            100.0 * SUM(CASE WHEN status IN ('Present', 'Late') THEN 1 ELSE 0 END) / COUNT(*),
            2
        )
    END
    FROM attendance
    WHERE student_id = p_student_id;
$$;

CREATE OR REPLACE FUNCTION fn_outstanding_balance(p_fee_id INTEGER)
RETURNS NUMERIC(10, 2)
LANGUAGE sql
STABLE
AS $$
    SELECT f.amount_due - COALESCE(SUM(p.amount_paid), 0)
    FROM fee f
    LEFT JOIN payment p ON p.fee_id = f.fee_id
    WHERE f.fee_id = p_fee_id
    GROUP BY f.amount_due;
$$;

CREATE OR REPLACE FUNCTION fn_grade(p_percentage NUMERIC)
RETURNS VARCHAR(2)
LANGUAGE plpgsql
IMMUTABLE
AS $$
BEGIN
    IF p_percentage IS NULL THEN
        RETURN 'NA';
    ELSIF p_percentage >= 85 THEN
        RETURN 'A';
    ELSIF p_percentage >= 70 THEN
        RETURN 'B';
    ELSIF p_percentage >= 55 THEN
        RETURN 'C';
    ELSIF p_percentage >= 40 THEN
        RETURN 'D';
    ELSE
        RETURN 'F';
    END IF;
END;
$$;
