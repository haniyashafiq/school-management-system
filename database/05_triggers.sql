-- Integrity and audit live in the database so they cannot be bypassed by the UI.

CREATE OR REPLACE FUNCTION trg_audit_row()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_id INTEGER;
BEGIN
    IF TG_OP = 'DELETE' THEN
        v_id := COALESCE(
            (to_jsonb(OLD) ->> TG_ARGV[0])::INTEGER,
            0
        );
        INSERT INTO audit_log (table_name, record_id, action, changed_by, old_values)
        VALUES (TG_TABLE_NAME, v_id, 'DELETE', current_user, to_jsonb(OLD));
        RETURN OLD;
    ELSIF TG_OP = 'UPDATE' THEN
        v_id := COALESCE((to_jsonb(NEW) ->> TG_ARGV[0])::INTEGER, 0);
        INSERT INTO audit_log (table_name, record_id, action, changed_by, old_values, new_values)
        VALUES (TG_TABLE_NAME, v_id, 'UPDATE', current_user, to_jsonb(OLD), to_jsonb(NEW));
        RETURN NEW;
    ELSE
        v_id := COALESCE((to_jsonb(NEW) ->> TG_ARGV[0])::INTEGER, 0);
        INSERT INTO audit_log (table_name, record_id, action, changed_by, new_values)
        VALUES (TG_TABLE_NAME, v_id, 'INSERT', current_user, to_jsonb(NEW));
        RETURN NEW;
    END IF;
END;
$$;

CREATE TRIGGER trg_audit_student
AFTER INSERT OR UPDATE OR DELETE ON student
FOR EACH ROW EXECUTE FUNCTION trg_audit_row('student_id');

CREATE TRIGGER trg_audit_fee
AFTER INSERT OR UPDATE OR DELETE ON fee
FOR EACH ROW EXECUTE FUNCTION trg_audit_row('fee_id');

CREATE TRIGGER trg_audit_result
AFTER INSERT OR UPDATE OR DELETE ON result
FOR EACH ROW EXECUTE FUNCTION trg_audit_row('result_id');

CREATE OR REPLACE FUNCTION trg_result_marks_cap()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_max INTEGER;
BEGIN
    SELECT total_marks INTO v_max
    FROM evaluation
    WHERE evaluation_id = NEW.evaluation_id;

    IF NEW.obtained_marks > v_max THEN
        RAISE EXCEPTION 'obtained_marks % exceeds total_marks %', NEW.obtained_marks, v_max;
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_result_marks_cap
BEFORE INSERT OR UPDATE ON result
FOR EACH ROW EXECUTE FUNCTION trg_result_marks_cap();

CREATE OR REPLACE FUNCTION trg_prevent_overpayment()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_due  NUMERIC;
    v_paid NUMERIC;
BEGIN
    SELECT amount_due INTO v_due FROM fee WHERE fee_id = NEW.fee_id;
    SELECT COALESCE(SUM(amount_paid), 0) INTO v_paid
    FROM payment
    WHERE fee_id = NEW.fee_id
      AND payment_id IS DISTINCT FROM NEW.payment_id;

    IF v_paid + NEW.amount_paid > v_due THEN
        RAISE EXCEPTION 'Payment rejected: % + % exceeds amount due %',
            v_paid, NEW.amount_paid, v_due;
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_prevent_overpayment
BEFORE INSERT OR UPDATE ON payment
FOR EACH ROW EXECUTE FUNCTION trg_prevent_overpayment();

CREATE OR REPLACE FUNCTION trg_update_fee_status()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_fee_id INTEGER;
    v_due    NUMERIC;
    v_paid   NUMERIC;
    v_status VARCHAR(10);
BEGIN
    v_fee_id := COALESCE(NEW.fee_id, OLD.fee_id);
    SELECT amount_due INTO v_due FROM fee WHERE fee_id = v_fee_id;
    SELECT COALESCE(SUM(amount_paid), 0) INTO v_paid
    FROM payment
    WHERE fee_id = v_fee_id;

    IF v_paid <= 0 THEN
        v_status := 'Unpaid';
    ELSIF v_paid < v_due THEN
        v_status := 'Partial';
    ELSE
        v_status := 'Paid';
    END IF;

    UPDATE fee SET status = v_status WHERE fee_id = v_fee_id;
    RETURN COALESCE(NEW, OLD);
END;
$$;

CREATE TRIGGER trg_update_fee_status
AFTER INSERT OR UPDATE OR DELETE ON payment
FOR EACH ROW EXECUTE FUNCTION trg_update_fee_status();
