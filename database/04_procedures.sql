-- Application API. Flask calls these instead of writing business rules in Python.

CREATE OR REPLACE PROCEDURE sp_add_student(
    p_first_name     VARCHAR,
    p_last_name      VARCHAR,
    p_gender         VARCHAR,
    p_date_of_birth  DATE,
    p_guardian_name  VARCHAR,
    p_contact_no     VARCHAR,
    p_email          VARCHAR,
    p_address        VARCHAR,
    p_admission_date DATE,
    p_class_id       INTEGER
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_campus CHAR(3);
BEGIN
    SELECT campus_id INTO v_campus FROM class WHERE class_id = p_class_id;
    IF v_campus IS NULL THEN
        RAISE EXCEPTION 'Class % does not exist', p_class_id
            USING ERRCODE = 'foreign_key_violation';
    END IF;

    INSERT INTO student (
        first_name, last_name, gender, date_of_birth, guardian_name, contact_no,
        email, address, admission_date, class_id, campus_id
    ) VALUES (
        p_first_name, p_last_name, p_gender, p_date_of_birth, p_guardian_name,
        p_contact_no, NULLIF(p_email, ''), p_address, p_admission_date,
        p_class_id, v_campus
    );
END;
$$;

CREATE OR REPLACE PROCEDURE sp_mark_attendance(
    p_student_id INTEGER,
    p_course_id  INTEGER,
    p_att_date   DATE,
    p_status     VARCHAR
)
LANGUAGE plpgsql
AS $$
BEGIN
    INSERT INTO attendance (student_id, course_id, att_date, status)
    VALUES (p_student_id, p_course_id, p_att_date, p_status)
    ON CONFLICT (student_id, course_id, att_date)
    DO UPDATE SET status = EXCLUDED.status;
END;
$$;

CREATE OR REPLACE PROCEDURE sp_enter_marks(
    p_evaluation_id  INTEGER,
    p_student_id     INTEGER,
    p_obtained_marks NUMERIC
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_max INTEGER;
BEGIN
    SELECT total_marks INTO v_max
    FROM evaluation
    WHERE evaluation_id = p_evaluation_id;

    IF v_max IS NULL THEN
        RAISE EXCEPTION 'Evaluation % not found', p_evaluation_id;
    END IF;
    IF p_obtained_marks > v_max THEN
        RAISE EXCEPTION 'Marks % exceed total marks %', p_obtained_marks, v_max
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO result (evaluation_id, student_id, obtained_marks)
    VALUES (p_evaluation_id, p_student_id, p_obtained_marks)
    ON CONFLICT (evaluation_id, student_id)
    DO UPDATE SET obtained_marks = EXCLUDED.obtained_marks;
END;
$$;

CREATE OR REPLACE PROCEDURE sp_record_payment(
    p_fee_id INTEGER,
    p_amount NUMERIC,
    p_method VARCHAR
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_due  NUMERIC;
    v_paid NUMERIC;
BEGIN
    -- Serialize concurrent payments against the same fee row.
    SELECT amount_due INTO v_due
    FROM fee
    WHERE fee_id = p_fee_id
    FOR UPDATE;

    IF v_due IS NULL THEN
        RAISE EXCEPTION 'Fee % not found', p_fee_id;
    END IF;

    SELECT COALESCE(SUM(amount_paid), 0) INTO v_paid
    FROM payment
    WHERE fee_id = p_fee_id;

    IF v_paid + p_amount > v_due THEN
        RAISE EXCEPTION 'Payment of % would exceed outstanding balance %',
            p_amount, (v_due - v_paid)
            USING ERRCODE = 'check_violation';
    END IF;

    INSERT INTO payment (fee_id, amount_paid, payment_date, method)
    VALUES (p_fee_id, p_amount, CURRENT_DATE, p_method);
END;
$$;
