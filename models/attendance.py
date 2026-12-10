from extensions import db
from datetime import datetime


class Attendance(db.Model):
    __tablename__ = "attendance"

    id = db.Column(db.Integer, primary_key=True)

    employee_id = db.Column(
        db.Integer,
        db.ForeignKey("employees.id"),
        nullable=False
    )

    date = db.Column(
        db.Date,
        default=datetime.utcnow().date
    )

    check_in = db.Column(db.Time)

    check_out = db.Column(db.Time)

    status = db.Column(
        db.String(20),
        default="Present"
    )

    remarks = db.Column(db.String(200))

    employee = db.relationship(
        "Employee",
        backref="attendance_records"
    )
