-- Distributed simulation: HQ reaches campus fragments through postgres_fdw.
-- Run against school_hq as superuser after campus databases have been loaded.

CREATE EXTENSION IF NOT EXISTS postgres_fdw;

DROP SERVER IF EXISTS srv_khi CASCADE;
DROP SERVER IF EXISTS srv_lhr CASCADE;

CREATE SERVER srv_khi
    FOREIGN DATA WRAPPER postgres_fdw
    OPTIONS (host 'localhost', dbname 'school_khi', port '5432');

CREATE SERVER srv_lhr
    FOREIGN DATA WRAPPER postgres_fdw
    OPTIONS (host 'localhost', dbname 'school_lhr', port '5432');

CREATE USER MAPPING IF NOT EXISTS FOR PUBLIC SERVER srv_khi
    OPTIONS (user 'school_fdw', password 'school_fdw_pw');
CREATE USER MAPPING IF NOT EXISTS FOR PUBLIC SERVER srv_lhr
    OPTIONS (user 'school_fdw', password 'school_fdw_pw');

CREATE FOREIGN TABLE IF NOT EXISTS student_khi (
    student_id     INTEGER,
    first_name     VARCHAR(50),
    last_name      VARCHAR(50),
    gender         VARCHAR(10),
    date_of_birth  DATE,
    guardian_name  VARCHAR(100),
    contact_no     VARCHAR(20),
    email          VARCHAR(120),
    address        VARCHAR(255),
    admission_date DATE,
    class_id       INTEGER,
    campus_id      CHAR(3),
    is_archived    BOOLEAN
) SERVER srv_khi OPTIONS (schema_name 'public', table_name 'student');

CREATE FOREIGN TABLE IF NOT EXISTS student_lhr (
    student_id     INTEGER,
    first_name     VARCHAR(50),
    last_name      VARCHAR(50),
    gender         VARCHAR(10),
    date_of_birth  DATE,
    guardian_name  VARCHAR(100),
    contact_no     VARCHAR(20),
    email          VARCHAR(120),
    address        VARCHAR(255),
    admission_date DATE,
    class_id       INTEGER,
    campus_id      CHAR(3),
    is_archived    BOOLEAN
) SERVER srv_lhr OPTIONS (schema_name 'public', table_name 'student');

CREATE OR REPLACE VIEW dist_student AS
    SELECT * FROM student_khi
    UNION ALL
    SELECT * FROM student_lhr;

COMMENT ON VIEW dist_student IS
    'Reconstruction of the Student relation from horizontal campus fragments. Completeness: every HQ student with campus KHI or LHR appears in exactly one fragment. Disjointness: CHECK (campus_id = fragment campus) on each fragment. Reconstruction: UNION ALL of the two fragments.';

GRANT SELECT ON dist_student, student_khi, student_lhr TO school_app, school_readonly, school_admin;
