from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from sqlalchemy import func, or_

from extensions import db
from decorators import admin_required

from models.employee import Employee
from models.project import Project
from models.resource_allocation import ResourceAllocation

resource_allocation = Blueprint(
    "resource_allocation",
    __name__
)


# ======================================
# View Resource Allocations
# ======================================

@resource_allocation.route("/")
@login_required
@admin_required
def allocations():

    page = request.args.get("page", 1, type=int)
    search = request.args.get("search", "").strip()

    query = ResourceAllocation.query.join(Employee).join(Project)

    if search:

        query = query.filter(

            or_(

                Employee.employee_id.ilike(f"%{search}%"),

                Employee.first_name.ilike(f"%{search}%"),

                Employee.last_name.ilike(f"%{search}%"),

                Project.project_code.ilike(f"%{search}%"),

                Project.project_name.ilike(f"%{search}%")

            )

        )

    allocations = query.order_by(
        ResourceAllocation.created_at.desc()
    ).paginate(
        page=page,
        per_page=10,
        error_out=False
    )

    return render_template(
        "admin/resource_allocations.html",
        allocations=allocations,
        search=search
    )


# ======================================
# Add Allocation
# ======================================

@resource_allocation.route("/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_allocation():

    selected_employee = request.args.get(
        "employee_id",
        type=int
    )

    selected_project = request.args.get(
        "project_id",
        type=int
    )

    employees = Employee.query.filter_by(
        status="Active"
    ).order_by(Employee.first_name).all()

    projects = Project.query.filter(
        Project.status != "Completed"
    ).order_by(Project.project_name).all()

    if request.method == "POST":

        employee_id = int(request.form["employee_id"])

        project_id = int(request.form["project_id"])

        allocation_percentage = int(
            request.form["allocation_percentage"]
        )

        role = request.form["role"]

        allocation_start = request.form["allocation_start"]

        allocation_end = request.form["allocation_end"]

        status = request.form["status"]

        current = db.session.query(

            func.coalesce(

                func.sum(
                    ResourceAllocation.allocation_percentage
                ),

                0

            )

        ).filter(

            ResourceAllocation.employee_id == employee_id,

            ResourceAllocation.status == "Allocated"

        ).scalar()

        if current + allocation_percentage > 100:

            flash(
                "Employee allocation exceeds 100%.",
                "danger"
            )

            return redirect(
                url_for(
                    "resource_allocation.add_allocation"
                )
            )

        allocation = ResourceAllocation(

            employee_id=employee_id,

            project_id=project_id,

            allocation_percentage=allocation_percentage,

            role=role,

            allocation_start=allocation_start,

            allocation_end=allocation_end,

            status=status

        )

        db.session.add(allocation)

        project = Project.query.get(project_id)

        if project:
            project.current_team_size += 1

        db.session.commit()

        flash(
            "Resource Allocated Successfully.",
            "success"
        )

        return redirect(
            url_for(
                "resource_allocation.allocations"
            )
        )

    return render_template(

        "admin/add_allocation.html",

        employees=employees,

        projects=projects,

        selected_employee=selected_employee,

        selected_project=selected_project

    )


# ======================================
# Edit Allocation
# ======================================

@resource_allocation.route(
    "/edit/<int:id>",
    methods=["GET", "POST"]
)
@login_required
@admin_required
def edit_allocation(id):

    allocation = ResourceAllocation.query.get_or_404(id)

    employees = Employee.query.filter_by(
        status="Active"
    ).all()

    projects = Project.query.all()

    if request.method == "POST":

        allocation.employee_id = request.form["employee_id"]

        allocation.project_id = request.form["project_id"]

        allocation.role = request.form["role"]

        allocation.allocation_percentage = request.form[
            "allocation_percentage"
        ]

        allocation.allocation_start = request.form[
            "allocation_start"
        ]

        allocation.allocation_end = request.form[
            "allocation_end"
        ]

        allocation.status = request.form["status"]

        db.session.commit()

        flash(
            "Allocation Updated Successfully.",
            "success"
        )

        return redirect(
            url_for(
                "resource_allocation.allocations"
            )
        )

    return render_template(

        "admin/edit_allocation.html",

        allocation=allocation,

        employees=employees,

        projects=projects

    )


# ======================================
# Delete Allocation
# ======================================

@resource_allocation.route("/delete/<int:id>")
@login_required
@admin_required
def delete_allocation(id):

    allocation = ResourceAllocation.query.get_or_404(id)

    project = Project.query.get(
        allocation.project_id
    )

    if project and project.current_team_size > 0:
        project.current_team_size -= 1

    db.session.delete(allocation)

    db.session.commit()

    flash(
        "Allocation Deleted Successfully.",
        "success"
    )

    return redirect(
        url_for(
            "resource_allocation.allocations"
        )
    )
