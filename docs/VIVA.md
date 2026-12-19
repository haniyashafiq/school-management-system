# Viva sheet

## Why PostgreSQL?

The CCA brief allows it. PostgreSQL 18 is installed here, Lab 07 already used `EXPLAIN`, and SQL Server is not installed. The report states the change from the proposal.

## Procedure vs trigger

A **procedure** is the application API: Flask calls `sp_record_payment` so the payment and the lock live in one transaction the programmer starts. A **trigger** is an integrity rule that must fire even if someone uses `psql` and skips the procedure. Overpayment is rejected by both: the procedure checks the balance under `FOR UPDATE`, and `trg_prevent_overpayment` is the last line of defence.

## How a payment rolls back

`sp_record_payment` locks the fee row (`SELECT ... FOR UPDATE`), sums existing payments, and inserts only if the new amount fits. If the amount is too large, it `RAISE EXCEPTION`. PostgreSQL aborts that transaction, so no payment row remains. Two sessions racing on the same fee serialize on the row lock; the second session either waits or, after the first commit, is rejected by the overpayment trigger.

## How the index changed the plan

`evidence/explain_before_indexes.txt` is a sequential scan on `student`/`attendance` for `last_name = 'Khan'` on the generated data. After `idx_student_last_name` and `idx_attendance_date`, `explain_after_indexes.txt` uses index scans or bitmap scans. Lab 07 asked for this before/after comparison.

## Why notes live in MongoDB

A counsellor note is semi-structured: variable tags, free text, optional follow-up fields. That shape does not justify more 3NF tables. Each note **references** `student_id` in PostgreSQL (the student already has a relational identity). Tags are **embedded** in the note because they are small and always read with it. Labs 12–13: document model, CRUD, indexes, aggregation (`notes per student`, `events per day`).

## How campus fragments reconstruct

Students are partitioned by `campus_id`. `school_khi` has `CHECK (campus_id = 'KHI')`, `school_lhr` has `CHECK (campus_id = 'LHR')` — **disjointness**. Every HQ student with campus KHI or LHR is copied into exactly one fragment — **completeness**. HQ defines foreign tables and `CREATE VIEW dist_student AS SELECT * FROM student_khi UNION ALL SELECT * FROM student_lhr` — **reconstruction**. This is a Lab 12 simulation on one server, not a two-phase-commit cluster.

## Roles

`school_readonly` may read views. `school_app` is the Flask login role: execute procedures, limited DML. `school_admin` is a DBA-style role. Passwords for those roles are lab credentials, not production secrets.

## Recovery

PostgreSQL WAL is steal / no-force (Lab 06). Commit is durable when WAL is flushed. The practical demo is `pg_dump` / `pg_restore` into `school_hq_restore_test` (`evidence/backup_restore.txt`).
