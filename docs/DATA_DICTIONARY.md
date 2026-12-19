# Data dictionary

| Table | Column | Type | Rules |
| --- | --- | --- | --- |
| campus | campus_id | CHAR(3) | PK. Values KHI, LHR in the seed. |
| campus | campus_name, city | VARCHAR | NOT NULL |
| admin_user | admin_id | INTEGER identity | PK |
| admin_user | username | VARCHAR(50) | UNIQUE NOT NULL |
| admin_user | password_hash | VARCHAR(255) | Werkzeug hash, never store plaintext |
| admin_user | role_name | VARCHAR(20) | CHECK IN ('ADMIN','READONLY') |
| academic_year | year_id | INTEGER identity | PK |
| academic_year | year_name | VARCHAR(20) | UNIQUE |
| academic_year | start_date, end_date | DATE | CHECK end_date > start_date |
| class | class_id | INTEGER identity | PK |
| class | class_name, section | VARCHAR | UNIQUE with year_id and campus_id |
| class | year_id, campus_id | FK | ON DELETE RESTRICT |
| student | student_id | INTEGER identity | PK |
| student | gender | VARCHAR(10) | CHECK IN ('Male','Female') |
| student | guardian_name, contact_no, address | VARCHAR | NOT NULL as required by the proposal |
| student | email | VARCHAR(120) | UNIQUE, nullable |
| student | admission_date | DATE | NOT NULL |
| student | class_id, campus_id | FK | Campus copied from the class in `sp_add_student` |
| student | is_archived | BOOLEAN | Soft delete so FKs stay valid |
| course | course_code | VARCHAR(20) | UNIQUE |
| attendance | student_id, course_id, att_date | UNIQUE | One mark per lesson |
| attendance | status | VARCHAR(10) | Present, Absent, Late, Leave |
| evaluation | total_marks | INTEGER | 1..100 |
| result | obtained_marks | NUMERIC(6,2) | >= 0; trigger caps at total_marks |
| fee | amount_due | NUMERIC(10,2) | > 0 |
| fee | status | VARCHAR(10) | Paid, Partial, Unpaid; maintained by trigger |
| payment | amount_paid | NUMERIC(10,2) | > 0; overpayment trigger |
| payment | method | VARCHAR(20) | Cash, Bank, Online |
| audit_log | old_values, new_values | JSONB | Written by student/fee/result triggers |

## Views

- `vw_student_attendance_summary` — counts and `fn_attendance_percentage`
- `vw_fee_status` — due, paid, balance, status
- `vw_student_result_summary` — percentage and `fn_grade`
- `dist_student` — UNION ALL of Karachi and Lahore foreign tables

## Routines

| Name | Kind | Purpose |
| --- | --- | --- |
| fn_attendance_percentage | function | Present+Late over all marks |
| fn_outstanding_balance | function | amount_due minus payments |
| fn_grade | function | A–F from percentage |
| sp_add_student | procedure | Insert student with campus from class |
| sp_mark_attendance | procedure | Upsert unique attendance |
| sp_enter_marks | procedure | Insert or correct a result |
| sp_record_payment | procedure | `SELECT ... FOR UPDATE` then insert payment |
