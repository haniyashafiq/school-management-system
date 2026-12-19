from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Campus(db.Model):
    __tablename__ = "campus"
    campus_id = db.Column(db.String(3), primary_key=True)
    campus_name = db.Column(db.String(80), nullable=False)
    city = db.Column(db.String(40), nullable=False)


class AdminUser(db.Model):
    __tablename__ = "admin_user"
    admin_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    role_name = db.Column(db.String(20), nullable=False)
    last_login = db.Column(db.DateTime(timezone=True))


class AcademicYear(db.Model):
    __tablename__ = "academic_year"
    year_id = db.Column(db.Integer, primary_key=True)
    year_name = db.Column(db.String(20), unique=True, nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    classes = db.relationship("Class", backref="academic_year")


class Class(db.Model):
    __tablename__ = "class"
    class_id = db.Column(db.Integer, primary_key=True)
    class_name = db.Column(db.String(50), nullable=False)
    section = db.Column(db.String(10), nullable=False)
    year_id = db.Column(db.Integer, db.ForeignKey("academic_year.year_id"), nullable=False)
    campus_id = db.Column(db.String(3), db.ForeignKey("campus.campus_id"), nullable=False)
    campus = db.relationship("Campus")
    students = db.relationship("Student", backref="class_")
    courses = db.relationship("Course", backref="class_")


class Student(db.Model):
    __tablename__ = "student"
    student_id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    guardian_name = db.Column(db.String(100), nullable=False)
    contact_no = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120))
    address = db.Column(db.String(255), nullable=False)
    admission_date = db.Column(db.Date, nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey("class.class_id"), nullable=False)
    campus_id = db.Column(db.String(3), db.ForeignKey("campus.campus_id"), nullable=False)
    is_archived = db.Column(db.Boolean, nullable=False, default=False)
    campus = db.relationship("Campus")


class Course(db.Model):
    __tablename__ = "course"
    course_id = db.Column(db.Integer, primary_key=True)
    course_name = db.Column(db.String(100), nullable=False)
    course_code = db.Column(db.String(20), unique=True, nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey("class.class_id"), nullable=False)


class Attendance(db.Model):
    __tablename__ = "attendance"
    attendance_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.student_id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("course.course_id"), nullable=False)
    att_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(10), nullable=False)
    student = db.relationship("Student")
    course = db.relationship("Course")


class EvaluationType(db.Model):
    __tablename__ = "evaluation_type"
    type_id = db.Column(db.Integer, primary_key=True)
    type_name = db.Column(db.String(50), unique=True, nullable=False)
    weightage = db.Column(db.Numeric(5, 2), nullable=False)
    evaluations = db.relationship("Evaluation", backref="type")


class Evaluation(db.Model):
    __tablename__ = "evaluation"
    evaluation_id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("course.course_id"), nullable=False)
    type_id = db.Column(db.Integer, db.ForeignKey("evaluation_type.type_id"), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    total_marks = db.Column(db.Integer, nullable=False)
    eval_date = db.Column(db.Date, nullable=False)
    course = db.relationship("Course")


class Result(db.Model):
    __tablename__ = "result"
    result_id = db.Column(db.Integer, primary_key=True)
    evaluation_id = db.Column(db.Integer, db.ForeignKey("evaluation.evaluation_id"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("student.student_id"), nullable=False)
    obtained_marks = db.Column(db.Numeric(6, 2), nullable=False)
    evaluation = db.relationship("Evaluation")
    student = db.relationship("Student")


class Fee(db.Model):
    __tablename__ = "fee"
    fee_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.student_id"), nullable=False)
    year_id = db.Column(db.Integer, db.ForeignKey("academic_year.year_id"), nullable=False)
    fee_title = db.Column(db.String(80), nullable=False)
    amount_due = db.Column(db.Numeric(10, 2), nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(10), nullable=False, default="Unpaid")
    student = db.relationship("Student")
    payments = db.relationship("Payment", backref="fee")


class Payment(db.Model):
    __tablename__ = "payment"
    payment_id = db.Column(db.Integer, primary_key=True)
    fee_id = db.Column(db.Integer, db.ForeignKey("fee.fee_id"), nullable=False)
    amount_paid = db.Column(db.Numeric(10, 2), nullable=False)
    payment_date = db.Column(db.Date, nullable=False)
    method = db.Column(db.String(20), nullable=False)


class AuditLog(db.Model):
    __tablename__ = "audit_log"
    audit_id = db.Column(db.Integer, primary_key=True)
    table_name = db.Column(db.String(50), nullable=False)
    record_id = db.Column(db.Integer, nullable=False)
    action = db.Column(db.String(10), nullable=False)
    changed_at = db.Column(db.DateTime(timezone=True), nullable=False)
    changed_by = db.Column(db.String(50))
    old_values = db.Column(db.JSON)
    new_values = db.Column(db.JSON)
