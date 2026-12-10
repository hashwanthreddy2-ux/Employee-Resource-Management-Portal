from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from sqlalchemy import or_

from extensions import db
from decorators import admin_required

from models.project import Project

project = Blueprint("project", __name__)


# ============================
# Project List
# ============================

@project.route("/")
@login_required
@admin_required
def projects():

    page = request.args.get("page", 1, type=int)

    search = request.args.get("search", "")

    query = Project.query

    if search:

        query = query.filter(

            or_(

                Project.project_code.ilike(f"%{search}%"),

                Project.project_name.ilike(f"%{search}%"),

                Project.client_name.ilike(f"%{search}%"),

                Project.project_manager.ilike(f"%{search}%")

            )

        )

    projects = query.order_by(Project.project_name).paginate(

        page=page,

        per_page=10,

        error_out=False

    )

    return render_template(

        "admin/projects.html",

        projects=projects,

        search=search

    )


# ============================
# Add Project
# ============================

@project.route("/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_project():

    if request.method == "POST":

        project = Project(

            project_code=request.form["project_code"],

            project_name=request.form["project_name"],

            client_name=request.form["client_name"],

            project_manager=request.form["project_manager"],

            description=request.form["description"],

            start_date=request.form["start_date"],

            end_date=request.form["end_date"],

            priority=request.form["priority"],

            status=request.form["status"]

        )

        db.session.add(project)

        db.session.commit()

        flash(

            "Project Added Successfully.",

            "success"

        )

        return redirect(

            url_for("project.projects")

        )

    return render_template(

        "admin/add_project.html"

    )


# ============================
# Edit Project
# ============================

@project.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
@admin_required
def edit_project(id):

    project = Project.query.get_or_404(id)

    if request.method == "POST":

        project.project_code = request.form["project_code"]

        project.project_name = request.form["project_name"]

        project.client_name = request.form["client_name"]

        project.project_manager = request.form["project_manager"]

        project.description = request.form["description"]

        project.start_date = request.form["start_date"]

        project.end_date = request.form["end_date"]

        project.priority = request.form["priority"]

        project.status = request.form["status"]

        db.session.commit()

        flash(

            "Project Updated Successfully.",

            "success"

        )

        return redirect(

            url_for("project.projects")

        )

    return render_template(

        "admin/edit_project.html",

        project=project

    )


# ============================
# Delete Project
# ============================

@project.route("/delete/<int:id>")
@login_required
@admin_required
def delete_project(id):

    project = Project.query.get_or_404(id)

    db.session.delete(project)

    db.session.commit()

    flash(

        "Project Deleted Successfully.",

        "success"

    )

    return redirect(

        url_for("project.projects")

    )
