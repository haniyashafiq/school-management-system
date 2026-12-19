-- Oracle LiveSQL appendix for CSC-470 Labs 01-02.
-- PostgreSQL is the operational DBMS. Paste this script into
-- https://livesql.oracle.com to demonstrate object-relational types
-- (CREATE TYPE, UNDER, REF, nested tables, member functions).

-- Nested collection of phone numbers
CREATE OR REPLACE TYPE phone_nt AS TABLE OF VARCHAR2(20);
/

CREATE OR REPLACE TYPE address_t AS OBJECT (
    line1 VARCHAR2(80),
    city  VARCHAR2(40),
    country VARCHAR2(40)
);
/

CREATE OR REPLACE TYPE person_t AS OBJECT (
    person_id NUMBER,
    full_name VARCHAR2(100),
    dob       DATE,
    home      address_t,
    phones    phone_nt,
    MEMBER FUNCTION age_years RETURN NUMBER
) NOT FINAL;
/

CREATE OR REPLACE TYPE BODY person_t AS
    MEMBER FUNCTION age_years RETURN NUMBER IS
    BEGIN
        RETURN TRUNC(MONTHS_BETWEEN(SYSDATE, dob) / 12);
    END;
END;
/

CREATE OR REPLACE TYPE student_t UNDER person_t (
    roll_no   VARCHAR2(20),
    campus_id VARCHAR2(3),
    MEMBER FUNCTION label RETURN VARCHAR2
);
/

CREATE OR REPLACE TYPE BODY student_t AS
    MEMBER FUNCTION label RETURN VARCHAR2 IS
    BEGIN
        RETURN full_name || ' (' || roll_no || ') @ ' || campus_id;
    END;
END;
/

CREATE OR REPLACE TYPE teacher_t UNDER person_t (
    employee_no VARCHAR2(20),
    subject     VARCHAR2(40)
);
/

-- Object tables and a REF from enrolment to a student object
CREATE TABLE person_obj OF person_t
    NESTED TABLE phones STORE AS person_phones;

CREATE TABLE student_obj OF student_t
    NESTED TABLE phones STORE AS student_phones;

INSERT INTO student_obj VALUES (
    student_t(
        1,
        'Ali Khan',
        DATE '2010-05-15',
        address_t('Gulshan', 'Karachi', 'Pakistan'),
        phone_nt('03001234001', '02134567890'),
        'KHI-001',
        'KHI'
    )
);

SELECT s.full_name, s.label() AS label, s.age_years() AS age, s.home.city
FROM student_obj s;

-- Cleanup when re-running in LiveSQL
-- DROP TABLE student_obj;
-- DROP TABLE person_obj;
-- DROP TYPE teacher_t;
-- DROP TYPE student_t;
-- DROP TYPE person_t;
-- DROP TYPE address_t;
-- DROP TYPE phone_nt;
