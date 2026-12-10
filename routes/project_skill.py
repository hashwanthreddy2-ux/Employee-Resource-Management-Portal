from flask import Blueprint, render_template, request, redirect, url_for, flash

from flask_login import login_required

from decorators import admin_required

from extensions import db

from models.project import Project
from models.skill import Skill
from models.project_required_skill import ProjectRequiredSkill

project_skill = Blueprint(
    "project_skill",
    __name__
)


@project_skill.route("/<int:project_id>")
@login_required
@admin_required
def project_skills(project_id):

    project = Project.query.get_or_404(project_id)

    skills = ProjectRequiredSkill.query.filter_by(
        project_id=project_id
    ).all()

    return render_template(
        "admin/project_skills.html",
        project=project,
        skills=skills
    )


@project_skill.route("/add/<int:project_id>", methods=["GET", "POST"])
@login_required
@admin_required
def add_project_skill(project_id):

    project = Project.query.get_or_404(project_id)

    all_skills = Skill.query.filter_by(status="Active").all()

    if request.method == "POST":

        skill = ProjectRequiredSkill(

            project_id=project_id,

            skill_id=request.form["skill_id"],

            minimum_rating=request.form["minimum_rating"],

            mandatory=request.form["mandatory"]

        )

        db.session.add(skill)

        db.session.commit()

        flash(
            "Required Skill Added.",
            "success"
        )

        return redirect(
            url_for(
                "project_skill.project_skills",
                project_id=project_id
            )
        )

    return render_template(
        "admin/add_project_skill.html",
        project=project,
        skills=all_skills
    )

@project_skill.route("/delete/<int:id>")
@login_required
@admin_required
def delete_project_skill(id):

    project_skill_record = ProjectRequiredSkill.query.get_or_404(id)

    project_id = project_skill_record.project_id

    db.session.delete(project_skill_record)
    db.session.commit()

    flash("Skill removed successfully.", "success")

    return redirect(
        url_for(
            "project_skill.project_skills",
            project_id=project_id
        )
    )
