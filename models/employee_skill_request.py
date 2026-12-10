from datetime import datetime
from extensions import db


class EmployeeSkillRequest(db.Model):
    __tablename__ = "employee_skill_requests"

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

    proficiency = db.Column(db.String(20))

    skill_rating = db.Column(db.Integer)

    experience_years = db.Column(db.Float)

    certified = db.Column(db.String(10))

    remarks = db.Column(db.String(255))

    request_type = db.Column(
        db.String(20),
        default="Add"
    )
    # Add / Edit / Delete

    status = db.Column(
        db.String(20),
        default="Pending"
    )
    # Pending / Approved / Rejected

    manager_remarks = db.Column(db.String(255))

    requested_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    reviewed_at = db.Column(db.DateTime)

    employee = db.relationship(
        "Employee",
        backref="skill_requests"
    )

    skill = db.relationship(
        "Skill",
        backref="skill_requests"
    )
