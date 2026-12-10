from datetime import datetime
from extensions import db


class Project(db.Model):
    __tablename__ = "projects"

    id = db.Column(db.Integer, primary_key=True)

    project_code = db.Column(db.String(20), unique=True, nullable=False)

    project_name = db.Column(db.String(150), nullable=False)

    client_name = db.Column(db.String(150), nullable=False)

    project_type = db.Column(db.String(50))

    required_team_size = db.Column(
        db.Integer,
        default=1
    )

    current_team_size = db.Column(
        db.Integer,
        default=0
    )

    project_manager = db.Column(db.String(100))

    description = db.Column(db.Text)

    start_date = db.Column(db.Date)

    end_date = db.Column(db.Date)

    priority = db.Column(db.String(20), default="Medium")

    status = db.Column(db.String(20), default="Planning")

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Project {self.project_name}>"
