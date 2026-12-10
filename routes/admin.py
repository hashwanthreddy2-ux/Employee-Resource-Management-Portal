from flask import Blueprint, render_template, request, redirect, url_for, flash

from flask_login import login_required
from sqlalchemy import or_
from decorators import admin_required

from extensions import db
from models.employee import Employee
from models.department import Department
from models.attendance import Attendance
from models.employee import Employee
from models.leave import Leave
from models.user import User
from werkzeug.security import generate_password_hash

from datetime import datetime

from decorators import admin_required

admin = Blueprint("admin", __name__)


# ======================================================
# ADMIN DASHBOARD
# ======================================================

@admin.route("/")
@login_required
@admin_required
def dashboard():

    total_employees = Employee.query.count()

    active_employees = Employee.query.filter_by(status="Active").count()

    inactive_employees = Employee.query.filter_by(status="Inactive").count()

    departments = (
        db.session.query(Employee.department)
        .filter(Employee.department.isnot(None))
        .filter(Employee.department != "")
        .distinct()
        .all()
    )

    total_departments = len(departments)

    recent_employees = (
        Employee.query
        .order_by(Employee.id.desc())
        .limit(5)
        .all()
    )

    department_data = (
        db.session.query(
            Employee.department,
            db.func.count(Employee.id)
        )
        .group_by(Employee.department)
        .all()
    )

    dept_labels = [row[0] for row in department_data]
    dept_counts = [row[1] for row in department_data]

    return render_template(
        "admin/dashboard.html",
        total_employees=total_employees,
        active_employees=active_employees,
        inactive_employees=inactive_employees,
        total_departments=total_departments,
        recent_employees=recent_employees,
        dept_labels=dept_labels,
        dept_counts=dept_counts
    )

# ======================================================
# VIEW DEPARTMENTS
# ======================================================

@admin.route("/departments")
@login_required
@admin_required
def departments():

    search = request.args.get("search", "").strip()
    page = request.args.get("page", 1, type=int)

    query = Department.query

    if search:
        query = query.filter(
            Department.department_name.ilike(f"%{search}%")
        )

    departments = db.paginate(
        query.order_by(Department.id.desc()),
        page=page,
        per_page=10,
        error_out=False
    )

    return render_template(
        "admin/departments.html",
        departments=departments,
        search=search
    )

# ======================================================
# ADD DEPARTMENT
# ======================================================

@admin.route("/add_department", methods=["GET", "POST"])
@login_required
@admin_required
def add_department():

    if request.method == "POST":

        # Check duplicate Department Code
        if Department.query.filter_by(
            department_code=request.form["department_code"]
        ).first():

            flash("Department Code already exists.", "danger")
            return redirect(request.url)

        # Check duplicate Department Name
        if Department.query.filter_by(
            department_name=request.form["department_name"]
        ).first():

            flash("Department Name already exists.", "danger")
            return redirect(request.url)

        department = Department(

            department_code=request.form["department_code"],

            department_name=request.form["department_name"],

            description=request.form["description"],

            status=request.form["status"]

        )

        db.session.add(department)
        db.session.commit()

        flash("Department added successfully!", "success")

        return redirect(url_for("admin.departments"))

    return render_template("admin/add_department.html")

# ======================================================
# EDIT DEPARTMENT
# ======================================================

@admin.route("/edit_department/<int:id>", methods=["GET", "POST"])
@login_required
@admin_required
def edit_department(id):

    department = Department.query.get_or_404(id)

    if request.method == "POST":

        department.department_code = request.form["department_code"]
        department.department_name = request.form["department_name"]
        department.department_head = request.form["department_head"]
        department.description = request.form["description"]
        department.status = request.form["status"]

        db.session.commit()

        flash("Department updated successfully!", "success")

        return redirect(url_for("admin.departments"))

    return render_template(
        "admin/edit_department.html",
        department=department
    )

# ======================================================
# DELETE DEPARTMENT
# ======================================================

@admin.route("/delete_department/<int:id>")
@login_required
@admin_required
def delete_department(id):

    department = Department.query.get_or_404(id)

    db.session.delete(department)
    db.session.commit()

    flash("Department deleted successfully!", "success")

    return redirect(url_for("admin.departments"))


# ======================================================
# ADD EMPLOYEE
# ======================================================

@admin.route("/add_employee", methods=["GET", "POST"])
@login_required
@admin_required
def add_employee():

    if request.method == "POST":

        # Validation
        if User.query.filter_by(username=request.form["username"]).first():
            flash("Username already exists.", "danger")
            return redirect(request.url)

        if User.query.filter_by(email=request.form["email"]).first():
            flash("Email already exists.", "danger")
            return redirect(request.url)

        if Employee.query.filter_by(employee_id=request.form["employee_id"]).first():
            flash("Employee ID already exists.", "danger")
            return redirect(request.url)

        user = User(
            username=request.form["username"],
            email=request.form["email"],
            password=generate_password_hash(
            request.form["password"],
            method="pbkdf2:sha256"
            ),
            role=request.form["role"],
            status="Active"
        )

        db.session.add(user)
        db.session.flush()

        employee = Employee(
            employee_id=request.form["employee_id"],
            user_id=user.id,
            first_name=request.form["first_name"],
            last_name=request.form["last_name"],
            email=request.form["email"],
            phone=request.form["phone"],
            department=request.form["department"],
            designation=request.form["designation"],
            salary=float(request.form["salary"] or 0),
            manager_id=request.form.get("manager_id") or None,
            status="Active"
        )

        db.session.add(employee)

        # Automatically assign Department Head
        if request.form["role"] == "Manager":

            department = Department.query.filter_by(
                department_name=request.form["department"]
            ).first()

            if department:
                department.department_head = employee.full_name
        db.session.commit()

        flash("Employee and User created successfully.", "success")

        return redirect(url_for("admin.employees"))

    departments = Department.query.filter_by(status="Active").all()


    managers = Employee.query.filter_by(status="Active").filter(
        Employee.designation.ilike("%manager%")
    ).all()

    return render_template(
        "admin/add_employee.html",
        departments=departments,
        managers=managers
    )


# ======================================================
# VIEW & SEARCH EMPLOYEES
# ======================================================

@admin.route("/employees")
@login_required
@admin_required
def employees():

    search = request.args.get("search", "").strip()
    page = request.args.get("page", 1, type=int)

    query = Employee.query

    if search:
        query = query.filter(
            or_(
                Employee.employee_id.ilike(f"%{search}%"),
                Employee.first_name.ilike(f"%{search}%"),
                Employee.last_name.ilike(f"%{search}%"),
                Employee.email.ilike(f"%{search}%"),
                Employee.department.ilike(f"%{search}%")
            )
        )

    employees = db.paginate(
        query.order_by(Employee.id.desc()),
        page=page,
        per_page=10,
        error_out=False
    )

    return render_template(
        "admin/employees.html",
        employees=employees,
        search=search
    )

# ======================================================
# EDIT EMPLOYEE
# ======================================================

@admin.route("/edit_employee/<int:employee_id>", methods=["GET", "POST"])
@login_required
@admin_required
def edit_employee(employee_id):

    employee = Employee.query.get_or_404(employee_id)

    if request.method == "POST":

        employee.employee_id = request.form["employee_id"]
        employee.first_name = request.form["first_name"]
        employee.last_name = request.form["last_name"]
        employee.email = request.form["email"]
        employee.phone = request.form["phone"]
        employee.department = request.form["department"]
        employee.designation = request.form["designation"]
        employee.salary = float(request.form["salary"])
        employee.status = request.form["status"]

        db.session.commit()

        flash("Employee updated successfully!", "success")

        return redirect(url_for("admin.employees"))

    departments = Department.query.filter_by(status="Active").all()

    return render_template(
        "admin/edit_employee.html",
        employee=employee,
        departments=departments
    )


# ======================================================
# DELETE EMPLOYEE
# ======================================================

@admin.route("/delete_employee/<int:employee_id>")
@login_required
@admin_required
def delete_employee(employee_id):

    employee = Employee.query.get_or_404(employee_id)

    db.session.delete(employee)
    db.session.commit()

    flash("Employee deleted successfully!", "success")

    return redirect(url_for("admin.employees"))

# ======================================================
# ATTENDANCE
# ======================================================

@admin.route("/attendance")
@login_required
@admin_required
def attendance():

    search = request.args.get("search", "").strip()
    date = request.args.get("date", "").strip()
    page = request.args.get("page", 1, type=int)

    query = Attendance.query.join(Employee)

    if search:
        query = query.filter(
            or_(
                Employee.employee_id.ilike(f"%{search}%"),
                Employee.first_name.ilike(f"%{search}%"),
                Employee.last_name.ilike(f"%{search}%")
            )
        )

    if date:
        query = query.filter(
            Attendance.date == datetime.strptime(
                date,
                "%Y-%m-%d"
            ).date()
        )

    attendance = db.paginate(
        query.order_by(
            Attendance.date.desc(),
            Attendance.id.desc()
        ),
        page=page,
        per_page=10,
        error_out=False
    )

    return render_template(
        "admin/attendance.html",
        attendance=attendance,
        search=search,
        date=date
    )


# ======================================================
# MARK ATTENDANCE
# ======================================================

@admin.route("/mark_attendance", methods=["GET", "POST"])
@login_required
@admin_required
def mark_attendance():

    employees = Employee.query.order_by(Employee.first_name).all()

    if request.method == "POST":

        check_in = None
        check_out = None

        if request.form["check_in"]:
            check_in = datetime.strptime(
                request.form["check_in"],
                "%H:%M"
            ).time()

        if request.form["check_out"]:
            check_out = datetime.strptime(
                request.form["check_out"],
                "%H:%M"
            ).time()

        attendance = Attendance(

            employee_id=request.form["employee_id"],

            date=datetime.strptime(
                request.form["date"],
                "%Y-%m-%d"
            ).date(),

            check_in=check_in,

            check_out=check_out,

            status=request.form["status"],

            remarks=request.form["remarks"]

        )

        db.session.add(attendance)
        db.session.commit()

        flash(
            "Attendance marked successfully!",
            "success"
        )

        return redirect(url_for("admin.attendance"))

    return render_template(
        "admin/mark_attendance.html",
        employees=employees
    )

# ======================================================
# LEAVE MANAGEMENT
# ======================================================

@admin.route("/leave")
@login_required
@admin_required
def leave():

    search = request.args.get("search", "").strip()
    page = request.args.get("page", 1, type=int)

    query = Leave.query.join(Employee)

    if search:
        query = query.filter(
            or_(
                Employee.employee_id.ilike(f"%{search}%"),
                Employee.first_name.ilike(f"%{search}%"),
                Employee.last_name.ilike(f"%{search}%"),
                Leave.leave_type.ilike(f"%{search}%"),
                Leave.status.ilike(f"%{search}%")
            )
        )

    leave_requests = db.paginate(
        query.order_by(Leave.id.desc()),
        page=page,
        per_page=10,
        error_out=False
    )

    return render_template(
        "admin/leave.html",
        leave_requests=leave_requests,
        search=search
    )


# ======================================================
# APPLY LEAVE
# ======================================================

@admin.route("/apply_leave", methods=["GET", "POST"])
@login_required
@admin_required
def apply_leave():

    employees = Employee.query.order_by(Employee.first_name).all()

    if request.method == "POST":

        leave = Leave(

            employee_id=request.form["employee_id"],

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

            status=request.form["status"]

        )

        db.session.add(leave)
        db.session.commit()

        flash(
            "Leave request added successfully!",
            "success"
        )

        return redirect(url_for("admin.leave"))

    return render_template(
        "admin/apply_leave.html",
        employees=employees
    )


# ======================================================
# EDIT LEAVE
# ======================================================

@admin.route("/edit_leave/<int:id>", methods=["GET", "POST"])
@login_required
@admin_required
def edit_leave(id):

    leave = Leave.query.get_or_404(id)

    employees = Employee.query.order_by(Employee.first_name).all()

    if request.method == "POST":

        leave.employee_id = request.form["employee_id"]

        leave.leave_type = request.form["leave_type"]

        leave.start_date = datetime.strptime(
            request.form["start_date"],
            "%Y-%m-%d"
        ).date()

        leave.end_date = datetime.strptime(
            request.form["end_date"],
            "%Y-%m-%d"
        ).date()

        leave.reason = request.form["reason"]

        leave.status = request.form["status"]

        db.session.commit()

        flash(
            "Leave updated successfully!",
            "success"
        )

        return redirect(url_for("admin.leave"))

    return render_template(
        "admin/edit_leave.html",
        leave=leave,
        employees=employees
    )


# ======================================================
# DELETE LEAVE
# ======================================================

@admin.route("/delete_leave/<int:id>")
@login_required
@admin_required
def delete_leave(id):

    leave = Leave.query.get_or_404(id)

    db.session.delete(leave)
    db.session.commit()

    flash(
        "Leave deleted successfully!",
        "success"
    )

    return redirect(url_for("admin.leave"))


# ======================================================
# TEST ROUTE
# ======================================================

@admin.route("/test")
def test():
    return "ADMIN TEST WORKS"
