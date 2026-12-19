# Entity-relationship diagram

The operational schema is in third normal form. Each non-key attribute depends on the whole primary key and not on another non-key attribute. Fee status is derived from `payment` totals by a trigger, so Paid / Partial / Unpaid is not stored as an independent fact that could disagree with the payments.

```mermaid
erDiagram
    CAMPUS ||--o{ CLASS : hosts
    CAMPUS ||--o{ STUDENT : enrols
    ACADEMIC_YEAR ||--o{ CLASS : contains
    ACADEMIC_YEAR ||--o{ FEE : billed_in
    CLASS ||--o{ STUDENT : has
    CLASS ||--o{ COURSE : offers
    STUDENT ||--o{ ATTENDANCE : marked
    STUDENT ||--o{ RESULT : scores
    STUDENT ||--o{ FEE : owes
    COURSE ||--o{ ATTENDANCE : taken
    COURSE ||--o{ EVALUATION : assessed
    EVALUATION_TYPE ||--o{ EVALUATION : classifies
    EVALUATION ||--o{ RESULT : records
    FEE ||--o{ PAYMENT : settled_by
    ADMIN_USER {
        int admin_id PK
        string username UK
        string role_name
    }
    CAMPUS {
        string campus_id PK
        string campus_name
        string city
    }
    ACADEMIC_YEAR {
        int year_id PK
        string year_name UK
    }
    CLASS {
        int class_id PK
        string class_name
        string section
        int year_id FK
        string campus_id FK
    }
    STUDENT {
        int student_id PK
        string first_name
        string last_name
        string guardian_name
        string contact_no
        string email UK
        date admission_date
        int class_id FK
        string campus_id FK
    }
    COURSE {
        int course_id PK
        string course_code UK
        int class_id FK
    }
    ATTENDANCE {
        int attendance_id PK
        int student_id FK
        int course_id FK
        date att_date
        string status
    }
    EVALUATION {
        int evaluation_id PK
        int course_id FK
        int type_id FK
        int total_marks
    }
    RESULT {
        int result_id PK
        int evaluation_id FK
        int student_id FK
        numeric obtained_marks
    }
    FEE {
        int fee_id PK
        int student_id FK
        int year_id FK
        numeric amount_due
        string status
    }
    PAYMENT {
        int payment_id PK
        int fee_id FK
        numeric amount_paid
        string method
    }
```

Attendance uniqueness `(student_id, course_id, att_date)` prevents two marks for the same lesson. Result uniqueness `(evaluation_id, student_id)` prevents two scores for the same paper. Foreign keys use `ON DELETE RESTRICT` so academic history cannot vanish when a class or student row is removed.
