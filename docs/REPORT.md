# School Management System — CSC-470 CCA Report

**Course:** CSC-470 Advance Database Lab  
**Activity:** Complex Computing Activity (20 marks)  
**Members:** Saniya Ahmed (02-134232-053), Haniya Shafiq (02-134232-070)  
**Operational DBMS:** PostgreSQL 18  
**Application:** Flask + Bootstrap  
**Also used:** MongoDB (notes/logs), Oracle LiveSQL appendix (object-relational types)

## 1. Introduction

This project is a school record system for two campuses (Karachi and Lahore). Staff authenticate, maintain student profiles, mark attendance by course and date, enter evaluation marks, record fee dues and payments, and run reports. The CCA brief requires modelling, indexing, transactions, concurrency, recovery, query optimization, database programming, integrity, security, administration, distributed databases, and modern database technologies. The group proposal listed those features against SQL Server. This submission keeps the functional requirements and implements them on PostgreSQL, which the brief allows.

## 2. Change from the proposal

SQL Server was named in the proposal. PostgreSQL is used instead because it is the DBMS already available on the demonstration machine and already used in Lab 07 and Assignments 2–3. MongoDB and campus fragmentation were added to cover the CCA topic list rather than only the original SQL Server bullet list. Oracle APEX (Lab 14) is out of scope: the approved proposal is a web application, and marks are for database methodology.

## 3. Seoul Accord attributes

The CCA requires at least two attributes. This work demonstrates:

- **Complex engineering problem solving:** a 3NF schema, set-oriented procedures, concurrency control on payments, and query-plan evidence on a generated dataset.
- **Modern tool usage:** PostgreSQL (procedures, triggers, FDW, `EXPLAIN`), MongoDB aggregations, and Flask as a thin client of those objects.

## 4. Conceptual and logical design

Entities follow the proposal: Admin, Academic Year, Class, Student, Course, Attendance, Evaluation Type, Evaluation, Result, Fee, Payment. Attendance is unique on `(student_id, course_id, att_date)`. Fees and payments are separate tables; Paid / Partial / Unpaid is derived from payment totals. Guardian, contact, address, and admission date sit on `student`. Junction tables `STUDENT_ATTENDANCE` and `EVALUATION_STUDENT_RESULT` from the prototype were dropped as redundant.

The design is in 3NF:

- Student name and guardian depend only on `student_id`.
- Course name depends on `course_id`; class offering is `course.class_id`.
- A payment amount depends on `payment_id` and references a fee; the fee total due depends on `fee_id`.

See `docs/ERD.md` and `docs/DATA_DICTIONARY.md`.

## 5. Physical design and indexing

Secondary indexes (`database/10_indexes.sql`) exist on last name, class, campus, attendance date, fee due date, fee status, and result student. They are created **after** the generated dataset so Lab 07-style plans can be compared. Evidence:

- `evidence/explain_before_indexes.txt`
- `evidence/explain_after_indexes.txt`

## 6. Database programming (Labs 09–11 mapped to PL/pgSQL)

Integrity does not live in Python.

- Functions: attendance percentage, outstanding balance, letter grade.
- Procedures: add student, mark attendance, enter marks, record payment. `sp_record_payment` uses `SELECT ... FOR UPDATE`.
- Triggers: audit student/fee/result; cap marks; reject overpayment; update fee status after a payment.

Flask calls `CALL sp_*` through SQLAlchemy.

## 7. Transactions, concurrency, recovery

Each procedure is one transaction. Concurrent payments on the same fee serialize on the fee row. `database/12_concurrency_demo.py` opens two sessions; one commit succeeds and the other is rejected. Lab 06 WAL/ARIES ideas: PostgreSQL uses write-ahead logging with steal/no-force buffers; a committed transaction has WAL on stable storage. Administration demo: `pg_dump` / `pg_restore` (`evidence/backup_restore.txt`).

## 8. Security and administration

Roles `school_readonly`, `school_admin`, and `school_app` (`database/07_roles.sql`). The web application connects as `school_app`. Staff login uses hashed passwords (`admin` / `Admin@123`) and a 30-minute session. Read-only users cannot POST changes.

## 9. Distributed simulation (Lab 12)

Horizontal fragmentation of `student` by `campus_id` into `school_khi` and `school_lhr`. Each fragment has a CHECK constraint (disjointness). HQ reconstructs with `postgres_fdw` and `dist_student` (completeness + reconstruction). This is a documented simulation on one server, not a multi-node two-phase-commit deployment.

## 10. MongoDB (Labs 12–13)

Collections `student_notes` and `activity_logs` hold 120 documents each, with indexes and aggregations. Notes **reference** the relational student id. Tags are **embedded**. Evidence: `evidence/mongo_aggregation.txt`.

## 11. Object-relational appendix (Labs 01–02)

`database/16_oracle_object_relational.sql` defines `person_t`, `student_t UNDER person_t`, `teacher_t`, nested `phone_nt`, `address_t`, and member functions. Run it on Oracle LiveSQL.

## 12. Application

Flask screens: login, dashboard, students (search/filter, profile, procedure-based insert), attendance by course, fees and payments, results, evaluations, courses, classes, reports from views, MongoDB notes. Default URL: `http://127.0.0.1:5000`.

## 13. Testing

`tests/test_integrity.py` covers login, duplicate attendance upsert, marks overflow, overpayment rollback, FK delete block, and last-name index presence. Run `pytest -q` after the database is loaded.

## 14. Lab-concept mapping

| Lab | Where it appears |
| --- | --- |
| 01–02 Oracle OR types | LiveSQL appendix |
| 03–04 file org / indexes | 3NF schema, secondary indexes, EXPLAIN |
| 06 recovery | WAL discussion + pg_dump |
| 07 optimization | before/after plans |
| 09–11 programming | functions, procedures, triggers |
| 12 distributed / NoSQL intro | FDW fragments + MongoDB model |
| 13 MongoDB | notes, indexes, aggregation |
| 14 APEX | out of scope (proposal is a web app) |

## 15. Work split

- **Saniya Ahmed:** schema, PostgreSQL objects, indexes, security, backup, generated data, execution-plan evidence.
- **Haniya Shafiq:** application integration, login, UI, MongoDB screens, report, demonstration.

Both members can explain the database objects in the viva (`docs/VIVA.md`).

## 16. Setup on this machine

See the project `README.md`. Copy `.env.example` to `.env`, set the PostgreSQL superuser password, then:

```
python database/setup_postgres.py
python database/run_evidence.py
pytest -q
python -m Backend.run
```

Login: `admin` / `Admin@123`.
