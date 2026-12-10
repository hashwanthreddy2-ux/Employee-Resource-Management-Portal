from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required

from extensions import db
from decorators import admin_required
from models.skill import Skill

skill = Blueprint("skill", __name__)


@skill.route("/")
@login_required
@admin_required
def list_skills():

    search = request.args.get("search", "")
    page = request.args.get("page", 1, type=int)

    query = Skill.query

    if search:
        query = query.filter(
            Skill.skill_name.contains(search)
        )

    skills = query.order_by(
        Skill.skill_name
    ).paginate(page=page, per_page=10)

    return render_template(
        "admin/skills.html",
        skills=skills,
        search=search
    )


@skill.route("/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_skill():

    if request.method == "POST":

        skill_name = request.form["skill_name"]
        category = request.form["category"]
        description = request.form["description"]
        status = request.form["status"]

        exists = Skill.query.filter_by(skill_name=skill_name).first()

        if exists:
            flash("Skill already exists.", "warning")
            return redirect(url_for("skill.add_skill"))

        new_skill = Skill(
            skill_name=skill_name,
            category=category,
            description=description,
            status=status
        )

        db.session.add(new_skill)
        db.session.commit()

        flash("Skill added successfully.", "success")
        return redirect(url_for("skill.list_skills"))

    return render_template("admin/add_skill.html")


@skill.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
@admin_required
def edit_skill(id):

    skill_data = Skill.query.get_or_404(id)

    if request.method == "POST":

        skill_data.skill_name = request.form["skill_name"]
        skill_data.category = request.form["category"]
        skill_data.description = request.form["description"]
        skill_data.status = request.form["status"]

        db.session.commit()

        flash("Skill updated successfully.", "success")
        return redirect(url_for("skill.list_skills"))

    return render_template(
        "admin/skills/edit.html",
        skill=skill_data
    )


@skill.route("/delete/<int:id>")
@login_required
@admin_required
def delete_skill(id):

    skill_data = Skill.query.get_or_404(id)

    db.session.delete(skill_data)
    db.session.commit()

    flash("Skill deleted successfully.", "success")

    return redirect(url_for("skill.list_skills"))
