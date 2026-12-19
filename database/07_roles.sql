-- Least-privilege roles. The Flask app connects as school_app.
-- Roles are cluster-wide; do not DROP them (other lab databases may depend on hq_sync).

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'school_readonly') THEN
        CREATE ROLE school_readonly LOGIN PASSWORD 'school_readonly_pw';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'school_admin') THEN
        CREATE ROLE school_admin LOGIN PASSWORD 'school_admin_pw';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'school_app') THEN
        CREATE ROLE school_app LOGIN PASSWORD 'school_app_pw';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'school_fdw') THEN
        CREATE ROLE school_fdw LOGIN PASSWORD 'school_fdw_pw';
    END IF;
END $$;

ALTER ROLE school_readonly WITH LOGIN PASSWORD 'school_readonly_pw';
ALTER ROLE school_admin    WITH LOGIN PASSWORD 'school_admin_pw';
ALTER ROLE school_app      WITH LOGIN PASSWORD 'school_app_pw';
ALTER ROLE school_fdw      WITH LOGIN PASSWORD 'school_fdw_pw';

GRANT CONNECT ON DATABASE school_hq TO school_readonly, school_admin, school_app, school_fdw;
GRANT USAGE ON SCHEMA public TO school_readonly, school_admin, school_app, school_fdw;

-- Read-only staff: views and lookup tables only.
GRANT SELECT ON
    vw_student_attendance_summary,
    vw_fee_status,
    vw_student_result_summary,
    campus, academic_year, class, course, evaluation_type
TO school_readonly;

-- Administrators: full DML on operational tables.
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO school_admin;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO school_admin;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO school_admin;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO school_admin;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO school_admin;

-- Application role: execute procedures and read views; limited table access for reports.
GRANT SELECT ON ALL TABLES IN SCHEMA public TO school_app;
GRANT INSERT, UPDATE, DELETE ON
    student, attendance, result, fee, payment, audit_log, admin_user,
    class, course, evaluation, evaluation_type, academic_year
TO school_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO school_app;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO school_app;
GRANT EXECUTE ON PROCEDURE sp_add_student(VARCHAR, VARCHAR, VARCHAR, DATE, VARCHAR, VARCHAR, VARCHAR, VARCHAR, DATE, INTEGER) TO school_app;
GRANT EXECUTE ON PROCEDURE sp_mark_attendance(INTEGER, INTEGER, DATE, VARCHAR) TO school_app;
GRANT EXECUTE ON PROCEDURE sp_enter_marks(INTEGER, INTEGER, NUMERIC) TO school_app;
GRANT EXECUTE ON PROCEDURE sp_record_payment(INTEGER, NUMERIC, VARCHAR) TO school_app;

-- HQ sync account used by postgres_fdw from the campus fragment databases.
GRANT SELECT ON student, class, course, attendance, fee, payment, result TO school_fdw;
