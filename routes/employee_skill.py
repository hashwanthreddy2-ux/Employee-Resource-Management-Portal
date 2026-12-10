from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from sqlalchemy import or_

from extensions import db
from decorators import admin_required

from models.employee import Employee
from models.skill import Skill
from models.employee_skill import EmployeeSkill

employee_skill = Blueprint("employee_skill", __name__)


# ===========================
# Employee Skills List
# ===========================
@employee_skill.route("/")
@login_required
@admin_required
def list_employee_skills():

    page = request.args.get("page", 1, type=int)
    search = request.args.get("search", "").strip()

    query = EmployeeSkill.query.join(Employee).join(Skill)

    if search:
        query = query.filter(
            or_(
                Employee.employee_id.ilike(f"%{search}%"),
                Employee.first_name.ilike(f"%{search}%"),
                Employee.last_name.ilike(f"%{search}%"),
                Employee.department.ilike(f"%{search}%"),
                Skill.skill_name.ilike(f"%{search}%")
            )
        )

    employee_skills = query.order_by(Employee.first_name).paginate(
        page=page,
        per_page=10,
        error_out=False
    )

    return render_template(
        "admin/employee_skills.html",
        employee_skills=employee_skills,
        search=search
    )


# ===========================
# Add Employee Skill
# ===========================
@employee_skill.route("/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_employee_skill():

    employees = Employee.query.filter_by(status="Active").order_by(Employee.first_name).all()

    skills = Skill.query.filter_by(status="Active").order_by(Skill.skill_name).all()

    if request.method == "POST":

        employee_id = request.form.get("employee_id")
        skill_id = request.form.get("skill_id")
        proficiency = request.form.get("proficiency")
        skill_rating = request.form.get("skill_rating")
        certified = request.form.get("certified")
        experience_years = request.form.get("experience_years")
        last_used = request.form.get("last_used")
        remarks = request.form.get("remarks")
        status = request.form.get("status")

        duplicate = EmployeeSkill.query.filter_by(
            employee_id=employee_id,
            skill_id=skill_id
        ).first()

        if duplicate:
            flash("Skill already assigned to this employee.", "warning")
            return redirect(url_for("employee_skill.add_employee_skill"))

        employee_skill_obj = EmployeeSkill(
            employee_id=employee_id,
            skill_id=skill_id,
            proficiency=proficiency,
            skill_rating=skill_rating,
            certified=certified,
            experience_years=experience_years,
            last_used=last_used if last_used else None,
            remarks=remarks,
            status=status
        )

        db.session.add(employee_skill_obj)
        db.session.commit()

        flash("Employee Skill added successfully.", "success")

        return redirect(url_for("employee_skill.list_employee_skills"))

    return render_template(
        "admin/add_employee_skill.html",
        employees=employees,
        skills=skills
    )


# ===========================
# Edit Employee Skill
# ===========================
@employee_skill.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
@admin_required
def edit_employee_skill(id):

    emp_skill = EmployeeSkill.query.get_or_404(id)

    employees = Employee.query.order_by(Employee.first_name).all()

    skills = Skill.query.order_by(Skill.skill_name).all()

    if request.method == "POST":

        emp_skill.employee_id = request.form.get("employee_id")
        emp_skill.skill_id = request.form.get("skill_id")
        emp_skill.proficiency = request.form.get("proficiency")
        emp_skill.skill_rating = request.form.get("skill_rating")
        emp_skill.certified = request.form.get("certified")
        emp_skill.experience_years = request.form.get("experience_years")
        emp_skill.last_used = request.form.get("last_used") or None
        emp_skill.remarks = request.form.get("remarks")
        emp_skill.status = request.form.get("status")

        db.session.commit()

        flash("Employee Skill updated successfully.", "success")

        return redirect(url_for("employee_skill.list_employee_skills"))

    return render_template(
        "admin/edit_employee_skill.html",
        emp_skill=emp_skill,
        employees=employees,
        skills=skills
    )


# ===========================
# Delete Employee Skill
# ===========================
@employee_skill.route("/delete/<int:id>")
@login_required
@admin_required
def delete_employee_skill(id):

    emp_skill = EmployeeSkill.query.get_or_404(id)

    db.session.delete(emp_skill)

    db.session.commit()

    flash("Employee Skill deleted successfully.", "success")

    return redirect(url_for("employee_skill.list_employee_skills"))
