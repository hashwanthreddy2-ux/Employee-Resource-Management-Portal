from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from datetime import datetime, date
from datetime import time

from decorators import employee_required

from models.attendance import Attendance
from models.leave import Leave
from models.employee_skill import EmployeeSkill
from models.resource_allocation import ResourceAllocation
from models.skill import Skill
from models.employee_skill import EmployeeSkill

from extensions import db

employee = Blueprint("employee", __name__)


def get_employee():
    return current_user.employee


# ================= Dashboard =================

@employee.route("/")
@login_required
@employee_required
def dashboard():

    emp = get_employee()

    if not emp:
        return render_template(
            "employee/dashboard.html",
            error="Employee profile not linked."
        )

    attendance = Attendance.query.filter_by(
        employee_id=emp.id
    ).count()

    leaves = Leave.query.filter_by(
        employee_id=emp.id
    ).all()

    skills = EmployeeSkill.query.filter_by(
        employee_id=emp.id
    ).all()

    projects = ResourceAllocation.query.filter_by(
        employee_id=emp.id
    ).all()

    return render_template(
        "employee/dashboard.html",
        employee=emp,
        attendance_count=attendance,
        leave_count=len(leaves),
        skills=skills,
        projects=projects
    )


# ================= My Profile =================

@employee.route("/profile")
@login_required
@employee_required
def profile():

    return render_template(
        "employee/profile.html",
        employee=get_employee()
    )


# ================= My Skills =================

@employee.route("/skills")
@login_required
@employee_required
def skills():

    emp = get_employee()

    employee_skills = EmployeeSkill.query.filter_by(
        employee_id=emp.id
    ).all()

    return render_template(
        "employee/skills.html",
        employee=emp,
        skills=employee_skills
    )


# ================= Attendance =================

@employee.route("/attendance")
@login_required
@employee_required
def attendance():

    emp = get_employee()

    attendance = Attendance.query.filter_by(
        employee_id=emp.id
    ).order_by(
        Attendance.date.desc()
    ).all()

    today_record = Attendance.query.filter_by(
        employee_id=emp.id,
        date=date.today()
    ).first()

    return render_template(
        "employee/attendance.html",
        employee=emp,
        attendance=attendance,
        today_record=today_record
    )

@employee.route("/attendance/checkin", methods=["POST"])
@login_required
@employee_required
def check_in():

    emp = get_employee()

    today = date.today()

    existing = Attendance.query.filter_by(
        employee_id=emp.id,
        date=today
    ).first()

    if existing:
        flash("You have already checked in today.", "warning")
        return redirect(url_for("employee.attendance"))

    record = Attendance(
        employee_id=emp.id,
        date=today,
        check_in=datetime.now().time(),
        status="Present"
    )

    db.session.add(record)
    db.session.commit()

    flash("Checked in successfully.", "success")

    return redirect(url_for("employee.attendance"))

@employee.route("/attendance/checkout", methods=["POST"])
@login_required
@employee_required
def check_out():

    emp = get_employee()

    today_record = Attendance.query.filter_by(
        employee_id=emp.id,
        date=date.today()
    ).first()

    if not today_record:
        flash("Please check in first.", "danger")
        return redirect(url_for("employee.attendance"))

    if today_record.check_out:
        flash("Already checked out.", "warning")
        return redirect(url_for("employee.attendance"))

    today_record.check_out = datetime.now().time()

    db.session.commit()

    flash("Checked out successfully.", "success")

    return redirect(url_for("employee.attendance"))


# ================= Leave =================

@employee.route("/leave", methods=["GET", "POST"])
@login_required
@employee_required
def leave():

    emp = get_employee()

    if request.method == "POST":

        leave = Leave(

            employee_id=emp.id,

            leave_type=request.form["leave_type"],

            start_date=datetime.strptime(
                request.form["start_date"],
                "%Y-%m-%d"
            ).date(),

            end_date=datetime.strptime(
                request.form["end_date"],
                "%Y-%m-%d"
            ).date(),

            reason=request.form["reason"],

            status="Pending"

        )

        db.session.add(leave)
        db.session.commit()

        flash(
            "Leave request submitted successfully.",
            "success"
        )

        return redirect(url_for("employee.leave"))

    leaves = Leave.query.filter_by(
        employee_id=emp.id
    ).order_by(
        Leave.start_date.desc()
    ).all()

    return render_template(
        "employee/leave.html",
        employee=emp,
        leaves=leaves
    )

# ================= Projects =================

@employee.route("/projects")
@login_required
@employee_required
def projects():

    emp = get_employee()

    projects = ResourceAllocation.query.filter_by(
        employee_id=emp.id
    ).all()

    return render_template(
        "employee/projects.html",
        employee=emp,
        projects=projects
    )

@employee.route("/skills/add", methods=["GET", "POST"])
@login_required
@employee_required
def add_skill():

    emp = get_employee()

    skills = Skill.query.filter_by(status="Active").order_by(
        Skill.skill_name
    ).all()

    if request.method == "POST":

        skill_id = request.form.get("skill_id")

        duplicate = EmployeeSkill.query.filter_by(
            employee_id=emp.id,
            skill_id=skill_id
        ).first()

        if duplicate:
            flash("You already have this skill.", "warning")
            return redirect(url_for("employee.add_skill"))

        new_skill = EmployeeSkill(

            employee_id=emp.id,

            skill_id=skill_id,

            proficiency=request.form.get("proficiency"),

            skill_rating=request.form.get("skill_rating"),

            certified=request.form.get("certified"),

            experience_years=request.form.get("experience_years"),

            last_used=request.form.get("last_used") or None,

            remarks=request.form.get("remarks"),

            status=request.form.get("status")

        )

        db.session.add(new_skill)
        db.session.commit()

        flash("Skill added successfully.", "success")

        return redirect(url_for("employee.skills"))

    return render_template(
        "employee/add_skill.html",
        skills=skills
    )

# ================= Edit Skill =================

@employee.route("/skills/edit/<int:id>", methods=["GET", "POST"])
@login_required
@employee_required
def edit_skill(id):

    emp = get_employee()

    emp_skill = EmployeeSkill.query.filter_by(
        id=id,
        employee_id=emp.id
    ).first_or_404()

    skills = Skill.query.filter_by(
        status="Active"
    ).order_by(Skill.skill_name).all()

    if request.method == "POST":

        duplicate = EmployeeSkill.query.filter(
            EmployeeSkill.employee_id == emp.id,
            EmployeeSkill.skill_id == request.form.get("skill_id"),
            EmployeeSkill.id != id
        ).first()

        if duplicate:
            flash("You already have this skill.", "warning")
            return redirect(url_for("employee.edit_skill", id=id))

        emp_skill.skill_id = request.form.get("skill_id")
        emp_skill.proficiency = request.form.get("proficiency")
        emp_skill.skill_rating = request.form.get("skill_rating")
        emp_skill.certified = request.form.get("certified")
        emp_skill.experience_years = request.form.get("experience_years")
        emp_skill.last_used = request.form.get("last_used") or None
        emp_skill.remarks = request.form.get("remarks")
        emp_skill.status = request.form.get("status")

        db.session.commit()

        flash("Skill updated successfully.", "success")

        return redirect(url_for("employee.skills"))

    return render_template(
        "employee/edit_skill.html",
        emp_skill=emp_skill,
        skills=skills
    )


# ================= Delete Skill =================

@employee.route("/skills/delete/<int:id>")
@login_required
@employee_required
def delete_skill(id):

    emp = get_employee()

    emp_skill = EmployeeSkill.query.filter_by(
        id=id,
        employee_id=emp.id
    ).first_or_404()

    db.session.delete(emp_skill)
    db.session.commit()

    flash("Skill deleted successfully.", "success")

    return redirect(url_for("employee.skills"))
