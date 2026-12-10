from extensions import db


class ProjectRequiredSkill(db.Model):

    __tablename__ = "project_required_skills"

    id = db.Column(db.Integer, primary_key=True)

    project_id = db.Column(
        db.Integer,
        db.ForeignKey("projects.id"),
        nullable=False
    )

    skill_id = db.Column(
        db.Integer,
        db.ForeignKey("skills.id"),
        nullable=False
    )

    minimum_rating = db.Column(
        db.Integer,
        default=3
    )

    mandatory = db.Column(
        db.String(10),
        default="Yes"
    )

    project = db.relationship(
        "Project",
        backref="required_skills"
    )

    skill = db.relationship(
        "Skill",
        backref="required_projects"
    )
