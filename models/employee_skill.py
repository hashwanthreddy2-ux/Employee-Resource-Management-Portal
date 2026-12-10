from datetime import datetime
from extensions import db


class EmployeeSkill(db.Model):
    __tablename__ = "employee_skills"

    id = db.Column(db.Integer, primary_key=True)

    employee_id = db.Column(
        db.Integer,
        db.ForeignKey("employees.id"),
        nullable=False
    )

    skill_id = db.Column(
        db.Integer,
        db.ForeignKey("skills.id"),
        nullable=False
    )

    proficiency = db.Column(
    db.String(20),
    nullable=False
    )

    skill_rating = db.Column(
        db.Integer,
        default=3
    )

    certified = db.Column(
        db.String(10),
        default="No"
    )

    experience_years = db.Column(
        db.Float,
        default=0
    )

    last_used = db.Column(db.Date)

    status = db.Column(
        db.String(20),
        default="Active"
    )

    remarks = db.Column(db.String(255))

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    employee = db.relationship(
        "Employee",
        backref=db.backref("employee_skills", lazy=True)
    )

    skill = db.relationship(
        "Skill",
        backref=db.backref("employee_skills", lazy=True)
    )
