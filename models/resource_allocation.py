from datetime import datetime
from extensions import db


class ResourceAllocation(db.Model):

    __tablename__ = "resource_allocations"

    id = db.Column(db.Integer, primary_key=True)

    employee_id = db.Column(
        db.Integer,
        db.ForeignKey("employees.id"),
        nullable=False
    )

    project_id = db.Column(
        db.Integer,
        db.ForeignKey("projects.id"),
        nullable=False
    )

    allocation_percentage = db.Column(
        db.Integer,
        nullable=False
    )

    role = db.Column(db.String(100))

    allocation_start = db.Column(db.Date)

    allocation_end = db.Column(db.Date)

    status = db.Column(
        db.String(20),
        default="Allocated"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    employee = db.relationship(
        "Employee",
        backref="allocations"
    )

    project = db.relationship(
        "Project",
        backref="allocations"
    )

    @property
    def is_active(self):
        return self.status == "Allocated"

    @property
    def is_completed(self):
        return self.status == "Released"

    @property
    def remaining_percentage(self):
        return 100 - self.allocation_percentage

    def __repr__(self):
        return (
            f"<ResourceAllocation "
            f"Employee={self.employee_id}, "
            f"Project={self.project_id}, "
            f"Allocation={self.allocation_percentage}%>"
        )
