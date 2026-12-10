from flask import (Blueprint,render_template,request,redirect,url_for,flash)

from flask_login import (login_required,current_user)

from decorators import manager_required
from extensions import db

from models.employee import Employee
from models.leave import Leave
from models.attendance import Attendance
from models.resource_allocation import ResourceAllocation
from models.employee_skill import EmployeeSkill
from models.project import Project
from models.project_required_skill import ProjectRequiredSkill
from models.employee_skill import EmployeeSkill

from sqlalchemy import or_

from datetime import datetime, date

manager = Blueprint("manager", __name__)


# ==========================================================
# Dashboard
# ==========================================================

@manager.route("/")
@login_required
@manager_required
def dashboard():

    if not current_user.employee:
        return render_template(
            "manager/dashboard.html",
            error="Manager profile not linked."
        )

    manager_emp = current_user.employee

    team_members = Employee.query.filter_by(
        manager_id=manager_emp.id
    ).all()

    team_ids = [emp.id for emp in team_members]

    pending_leaves = []
    attendance_count = 0
    allocations = []
    allocated_projects = 0
    available_employees = 0
    fully_allocated = 0
    average_utilization = 0
    critical_projects = 0

    if team_ids:

        pending_leaves = Leave.query.filter(
            Leave.employee_id.in_(team_ids),
            Leave.status == "Pending"
        ).all()

        attendance_count = Attendance.query.filter(
            Attendance.employee_id.in_(team_ids)
        ).count()

        allocations = ResourceAllocation.query.filter(
            ResourceAllocation.employee_id.in_(team_ids)
        ).all()

        allocated_projects = len(
            set(a.project_id for a in allocations)
        )
        # =====================================================
        # Dashboard Analytics
        # =====================================================


        if team_ids:

            for emp in team_members:

                allocation = db.session.query(
                    db.func.coalesce(
                        db.func.sum(ResourceAllocation.allocation_percentage),
                        0
                    )
                ).filter(
                    ResourceAllocation.employee_id == emp.id,
                    ResourceAllocation.status == "Allocated"
                ).scalar()

                allocation = float(allocation or 0)

                if allocation == 0:
                    available_employees += 1

                elif allocation >= 100:
                    fully_allocated += 1

            if len(team_members) > 0:

                total_percent = 0

                for emp in team_members:

                    allocation = db.session.query(
                        db.func.coalesce(
                            db.func.sum(ResourceAllocation.allocation_percentage),
                            0
                        )
                    ).filter(
                        ResourceAllocation.employee_id == emp.id,
                        ResourceAllocation.status == "Allocated"
                    ).scalar()

                    total_percent += float(allocation or 0)

                average_utilization = round(
                    total_percent / len(team_members),
                    1
                )

        projects = Project.query.filter(
            Project.project_manager ==
            manager_emp.full_name
        ).all()

        for project in projects:

            allocated = ResourceAllocation.query.filter_by(
                project_id=project.id,
                status="Allocated"
            ).count()

            if allocated < project.required_team_size * 0.5:
                critical_projects += 1

    return render_template(
        "manager/dashboard.html",

        total_team=len(team_members),

        attendance_count=attendance_count,

        pending_leave_count=len(pending_leaves),

        allocated_projects=allocated_projects,

        available_employees=available_employees,

        fully_allocated=fully_allocated,

        average_utilization=average_utilization,

        critical_projects=critical_projects,

        team_members=team_members,

        pending_leaves=pending_leaves
    )

# ==========================================================
# Team Members
# ==========================================================

@manager.route("/team_members")
@login_required
@manager_required
def team_members():

    manager_emp = current_user.employee

    # Get filter values
    search = request.args.get("search", "").strip()
    department = request.args.get("department", "")
    designation = request.args.get("designation", "")
    status = request.args.get("status", "")

    query = Employee.query.filter_by(manager_id=manager_emp.id)

    # Search by name or employee ID
    if search:
        query = query.filter(
            or_(
                Employee.full_name.ilike(f"%{search}%"),
                Employee.employee_id.ilike(f"%{search}%")
            )
        )

    # Department filter
    if department:
        query = query.filter(Employee.department == department)

    # Designation filter
    if designation:
        query = query.filter(Employee.designation == designation)

    # Status filter
    if status:
        query = query.filter(Employee.status == status)

    team = query.all()

    # Dropdown values
    departments = (
        db.session.query(Employee.department)
        .filter(Employee.manager_id == manager_emp.id)
        .distinct()
        .all()
    )

    designations = (
        db.session.query(Employee.designation)
        .filter(Employee.manager_id == manager_emp.id)
        .distinct()
        .all()
    )

    return render_template(
        "manager/team_members.html",
        team_members=team,
        departments=[d[0] for d in departments],
        designations=[d[0] for d in designations],
        search=search,
        department=department,
        designation=designation,
        status=status
    )


# ==========================================================
# Employee Profile
# ==========================================================

@manager.route("/employee/<int:employee_id>")
@login_required
@manager_required
def employee_profile(employee_id):

    employee = Employee.query.get_or_404(employee_id)

    if employee.manager_id != current_user.employee.id:
        flash("Unauthorized access.", "danger")
        return redirect(url_for("manager.team_members"))

    skills = EmployeeSkill.query.filter_by(
        employee_id=employee.id
    ).all()

    attendance = Attendance.query.filter_by(
        employee_id=employee.id
    ).order_by(
        Attendance.date.desc()
    ).limit(10).all()

    leaves = Leave.query.filter_by(
        employee_id=employee.id
    ).order_by(
        Leave.start_date.desc()
    ).all()

    allocations = ResourceAllocation.query.filter_by(
        employee_id=employee.id
    ).all()

    total_allocation = sum(
        allocation.allocation_percentage
        for allocation in allocations
    )

    if total_allocation == 0:
        availability = "Available"
    elif total_allocation < 100:
        availability = "Partially Allocated"
    else:
        availability = "Fully Allocated"

    return render_template(
        "manager/employee_profile.html",
        employee=employee,
        skills=skills,
        attendance=attendance,
        leaves=leaves,
        allocations=allocations,
        total_allocation=total_allocation,
        availability=availability
    )


# ==========================================================
# Projects
# ==========================================================

@manager.route("/projects")
@login_required
@manager_required
def projects():

    manager_name = current_user.employee.full_name

    projects = Project.query.filter(
        Project.project_manager == manager_name
    ).order_by(
        Project.project_name
    ).all()

    project_data = []

    for project in projects:

        active_allocations = ResourceAllocation.query.filter_by(
            project_id=project.id,
            status="Allocated"
        ).all()

        current_team_size = len(active_allocations)

        total_allocation = sum(
            allocation.allocation_percentage
            for allocation in active_allocations
        )

        utilization = 0

        if project.required_team_size > 0:
            utilization = round(
                (current_team_size /
                 project.required_team_size) * 100
            )

        project_data.append({

            "project": project,
            "team_size": current_team_size,
            "utilization": utilization,
            "allocation": total_allocation

        })

    return render_template(
        "manager/projects.html",
        project_data=project_data
    )

@manager.route("/project/<int:project_id>")
@login_required
@manager_required
def project_details(project_id):

    project = Project.query.get_or_404(project_id)

    allocations = (
        ResourceAllocation.query
        .filter_by(
            project_id=project.id,
            status="Allocated"
        )
        .all()
    )

    current_team_size = len(allocations)

    total_allocation = sum(
        allocation.allocation_percentage
        for allocation in allocations
    )

    utilization = 0

    if project.required_team_size > 0:
        utilization = round(
            (current_team_size /
             project.required_team_size) * 100
        )

    open_positions = max(
        0,
        project.required_team_size - current_team_size
    )

    if utilization >= 100:
        health = "Healthy"
        badge = "success"

    elif utilization >= 60:
        health = "Understaffed"
        badge = "warning"

    else:
        health = "Critical"
        badge = "danger"

    return render_template(
        "manager/project_details.html",
        project=project,
        allocations=allocations,
        current_team_size=current_team_size,
        total_allocation=total_allocation,
        utilization=utilization,
        open_positions=open_positions,
        health=health,
        badge=badge
    )

from datetime import date, datetime


@manager.route("/project/<int:project_id>/allocate", methods=["GET", "POST"])
@login_required
@manager_required
def allocate_employee(project_id):

    project = Project.query.get_or_404(project_id)

    manager_emp = current_user.employee

    team_members = Employee.query.filter_by(
        manager_id=manager_emp.id,
        status="Active"
    ).all()

    # -------------------------------------------------
    # SAVE ALLOCATION
    # -------------------------------------------------

    if request.method == "POST":

        employee_id = int(request.form["employee_id"])

        allocation_percentage = int(
            request.form["allocation_percentage"]
        )

        role = request.form["role"]

        allocation_start = request.form.get("allocation_start")
        allocation_end = request.form.get("allocation_end")

        existing = ResourceAllocation.query.filter_by(
            employee_id=employee_id,
            project_id=project.id,
            status="Allocated"
        ).first()

        if existing:

            flash(
                "Employee is already allocated to this project.",
                "warning"
            )

            return redirect(
                url_for(
                    "manager.allocate_employee",
                    project_id=project.id
                )
            )

        current_allocation = db.session.query(
            db.func.coalesce(
                db.func.sum(
                    ResourceAllocation.allocation_percentage
                ),
                0
            )
        ).filter(
            ResourceAllocation.employee_id == employee_id,
            ResourceAllocation.status == "Allocated"
        ).scalar()

        current_allocation = float(current_allocation or 0)

        if current_allocation + allocation_percentage > 100:

            flash(
                f"Employee already has {current_allocation}% allocation.",
                "danger"
            )

            return redirect(
                url_for(
                    "manager.allocate_employee",
                    project_id=project.id
                )
            )

        allocation = ResourceAllocation(

            employee_id=employee_id,

            project_id=project.id,

            allocation_percentage=allocation_percentage,

            role=role,

            allocation_start=datetime.strptime(
                allocation_start,
                "%Y-%m-%d"
            ).date() if allocation_start else None,

            allocation_end=datetime.strptime(
                allocation_end,
                "%Y-%m-%d"
            ).date() if allocation_end else None,

            status="Allocated"

        )

        db.session.add(allocation)
        db.session.commit()

        flash(
            "Employee allocated successfully.",
            "success"
        )

        return redirect(
            url_for(
                "manager.project_details",
                project_id=project.id
            )
        )

    # -------------------------------------------------
    # SMART RECOMMENDATION
    # -------------------------------------------------

    required_skills = ProjectRequiredSkill.query.filter_by(
        project_id=project.id
    ).all()

    recommendations = []

    for emp in team_members:

        emp_skills = EmployeeSkill.query.filter_by(
            employee_id=emp.id,
            status="Active"
        ).all()

        current_allocation = db.session.query(
            db.func.coalesce(
                db.func.sum(
                    ResourceAllocation.allocation_percentage
                ),
                0
            )
        ).filter(
            ResourceAllocation.employee_id == emp.id,
            ResourceAllocation.status == "Allocated"
        ).scalar()

        current_allocation = float(current_allocation or 0)

        matched = 0
        total_rating = 0

        for req in required_skills:

            for skill in emp_skills:

                if skill.skill_id == req.skill_id:

                    matched += 1
                    total_rating += skill.skill_rating

        if len(required_skills) > 0:
            skill_score = (matched / len(required_skills)) * 50
        else:
            skill_score = 0

        if matched > 0:
            avg_rating = total_rating / matched
            rating_score = (avg_rating / 5) * 30
        else:
            avg_rating = 0
            rating_score = 0

        availability_score = max(
            0,
            20 - (current_allocation / 100) * 20
        )

        total_score = round(
            skill_score +
            rating_score +
            availability_score,
            2
        )

        if total_score >= 90:
            status = "Highly Recommended"
            badge = "success"

        elif total_score >= 75:
            status = "Recommended"
            badge = "warning"

        else:
            status = "Limited Match"
            badge = "danger"

        recommendations.append({

            "employee": emp,

            "matched": matched,

            "required": len(required_skills),

            "rating": round(avg_rating, 1),

            "allocation": current_allocation,

            "score": total_score,

            "status": status,

            "badge": badge

        })

    recommendations.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return render_template(
        "manager/allocate_employee.html",
        project=project,
        team_members=team_members,
        recommendations=recommendations
    )

@manager.route("/allocation/<int:allocation_id>/release")
@login_required
@manager_required
def release_employee(allocation_id):

    allocation = ResourceAllocation.query.get_or_404(allocation_id)

    allocation.status = "Released"

    db.session.commit()

    flash(
        "Employee released successfully.",
        "success"
    )

    return redirect(
        url_for(
            "manager.project_details",
            project_id=allocation.project_id
        )
    )

# ==========================================================
# Team Attendance
# ==========================================================

@manager.route("/attendance")
@login_required
@manager_required
def attendance():

    manager_emp = current_user.employee

    team_ids = [
        emp.id for emp in Employee.query.filter_by(
            manager_id=manager_emp.id
        ).all()
    ]

    attendance_records = Attendance.query.filter(
        Attendance.employee_id.in_(team_ids)
    ).order_by(
        Attendance.date.desc()
    ).all()

    return render_template(
        "manager/attendance.html",
        attendance_records=attendance_records
    )


# ==========================================================
# Leave Requests
# ==========================================================

@manager.route("/leave_requests")
@login_required
@manager_required
def leave_requests():

    manager_emp = current_user.employee

    team_ids = [
        emp.id for emp in Employee.query.filter_by(
            manager_id=manager_emp.id
        ).all()
    ]

    leave_requests = Leave.query.filter(
        Leave.employee_id.in_(team_ids)
    ).order_by(
        Leave.start_date.desc()
    ).all()

    return render_template(
        "manager/leave_requests.html",
        leave_requests=leave_requests
    )

@manager.route("/leave/<int:leave_id>/approve")
@login_required
@manager_required
def approve_leave(leave_id):

    manager_emp = current_user.employee

    leave = Leave.query.get_or_404(leave_id)

    # Security: Manager can only approve leave for their own team
    if leave.employee.manager_id != manager_emp.id:
        flash("You are not authorized to perform this action.", "danger")
        return redirect(url_for("manager.leave_requests"))

    leave.status = "Approved"

    db.session.commit()

    flash("Leave request approved successfully.", "success")

    return redirect(url_for("manager.leave_requests"))


@manager.route("/leave/<int:leave_id>/reject")
@login_required
@manager_required
def reject_leave(leave_id):

    manager_emp = current_user.employee

    leave = Leave.query.get_or_404(leave_id)

    # Security: Manager can only reject leave for their own team
    if leave.employee.manager_id != manager_emp.id:
        flash("You are not authorized to perform this action.", "danger")
        return redirect(url_for("manager.leave_requests"))

    leave.status = "Rejected"

    db.session.commit()

    flash("Leave request rejected successfully.", "success")

    return redirect(url_for("manager.leave_requests"))

@manager.route("/my_attendance")
@login_required
@manager_required
def my_attendance():

    manager_emp = current_user.employee

    attendance_records = Attendance.query.filter_by(
        employee_id=manager_emp.id
    ).order_by(
        Attendance.date.desc()
    ).all()

    today_record = Attendance.query.filter_by(
        employee_id=manager_emp.id,
        date=date.today()
    ).first()

    return render_template(
        "manager/my_attendance.html",
        attendance_records=attendance_records,
        today_record=today_record
    )

@manager.route("/attendance/checkin", methods=["POST"])
@login_required
@manager_required
def check_in():

    attendance = Attendance(
        employee_id=current_user.employee.id,
        date=date.today(),
        check_in=datetime.now().time(),
        status="Present"
    )

    db.session.add(attendance)
    db.session.commit()

    flash("Checked in successfully!", "success")
    return redirect(url_for("manager.my_attendance"))

@manager.route("/attendance/checkout", methods=["POST"])
@login_required
@manager_required
def check_out():

    attendance = Attendance.query.filter_by(
        employee_id=current_user.employee.id,
        date=date.today()
    ).first()

    if attendance:
        attendance.check_out = datetime.now().time()
        db.session.commit()
        flash("Checked out successfully!", "success")

    return redirect(url_for("manager.my_attendance"))
