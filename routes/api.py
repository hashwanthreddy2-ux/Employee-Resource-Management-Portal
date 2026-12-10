from flask import Blueprint, jsonify, request
from extensions import db
from flask_login import current_user

from models.employee import Employee
from models.project import Project
from models.attendance import Attendance
from models.leave import Leave
from models.resource_allocation import ResourceAllocation

api = Blueprint("api", __name__, url_prefix="/api")


@api.before_request
def require_api_admin():
    """The optional API uses the same authenticated Admin session as the UI."""
    if not current_user.is_authenticated:
        return jsonify({"error": "Authentication required"}), 401
    if current_user.role != "Admin" or current_user.status != "Active":
        return jsonify({"error": "Administrator access required"}), 403


@api.route("/employees", methods=["POST"])
def create_employee():

    data = request.get_json()

    employee = Employee()

    employee.employee_id = data.get("employee_id")
    employee.first_name = data.get("first_name")
    employee.last_name = data.get("last_name")
    employee.email = data.get("email")
    employee.phone = data.get("phone")
    employee.alternate_phone = data.get("alternate_phone")
    employee.gender = data.get("gender")
    employee.address = data.get("address")
    employee.department = data.get("department")
    employee.designation = data.get("designation")
    employee.salary = data.get("salary")
    employee.employment_type = data.get("employment_type")
    employee.status = data.get("status", "Active")

    db.session.add(employee)
    db.session.commit()

    return jsonify({
        "message": "Employee created successfully"
    }), 201

@api.route("/employees/<int:id>", methods=["PUT"])
def update_employee(id):

    employee = Employee.query.get_or_404(id)

    data = request.get_json()

    employee.first_name = data.get("first_name", employee.first_name)
    employee.last_name = data.get("last_name", employee.last_name)
    employee.email = data.get("email", employee.email)
    employee.phone = data.get("phone", employee.phone)
    employee.department = data.get("department", employee.department)
    employee.designation = data.get("designation", employee.designation)
    employee.salary = data.get("salary", employee.salary)
    employee.status = data.get("status", employee.status)

    db.session.commit()

    return jsonify({
        "message": "Employee updated successfully"
    })

@api.route("/employees/<int:id>", methods=["DELETE"])
def delete_employee(id):

    employee = Employee.query.get_or_404(id)

    db.session.delete(employee)
    db.session.commit()

    return jsonify({
        "message": "Employee deleted successfully"
    })

@api.route("/", methods=["GET"])
def api_home():
    return jsonify({
        "message": "Employee Resource Management API",
        "version": "1.0",
        "status": "Running"
    })

@api.route("/projects", methods=["GET"])
def get_projects():

    projects = Project.query.all()

    project_list = []

    for project in projects:

        project_list.append({
            "id": project.id,
            "project_code": project.project_code,
            "project_name": project.project_name,
            "client_name": project.client_name,
            "project_type": project.project_type,
            "project_manager": project.project_manager,
            "priority": project.priority,
            "status": project.status,
            "required_team_size": project.required_team_size,
            "current_team_size": project.current_team_size,
            "start_date": str(project.start_date),
            "end_date": str(project.end_date)
        })

    return jsonify({
        "count": len(project_list),
        "projects": project_list
    })

@api.route("/projects/<int:id>", methods=["GET"])
def get_project(id):

    project = Project.query.get_or_404(id)

    return jsonify({
        "id": project.id,
        "project_code": project.project_code,
        "project_name": project.project_name,
        "client_name": project.client_name,
        "project_type": project.project_type,
        "project_manager": project.project_manager,
        "description": project.description,
        "priority": project.priority,
        "status": project.status,
        "required_team_size": project.required_team_size,
        "current_team_size": project.current_team_size,
        "start_date": str(project.start_date),
        "end_date": str(project.end_date)
    })

@api.route("/projects", methods=["POST"])
def create_project():

    data = request.get_json()

    project = Project()

    project.project_code = data.get("project_code")
    project.project_name = data.get("project_name")
    project.client_name = data.get("client_name")
    project.project_type = data.get("project_type")
    project.project_manager = data.get("project_manager")
    project.description = data.get("description")
    project.priority = data.get("priority", "Medium")
    project.status = data.get("status", "Planning")
    project.required_team_size = data.get("required_team_size", 1)
    project.current_team_size = data.get("current_team_size", 0)

    db.session.add(project)
    db.session.commit()

    return jsonify({
        "message": "Project created successfully"
    }), 201

@api.route("/projects/<int:id>", methods=["PUT"])
def update_project(id):

    project = Project.query.get_or_404(id)

    data = request.get_json()

    project.project_name = data.get("project_name", project.project_name)
    project.client_name = data.get("client_name", project.client_name)
    project.project_manager = data.get("project_manager", project.project_manager)
    project.priority = data.get("priority", project.priority)
    project.status = data.get("status", project.status)
    project.required_team_size = data.get(
        "required_team_size",
        project.required_team_size
    )
    project.current_team_size = data.get(
        "current_team_size",
        project.current_team_size
    )

    db.session.commit()

    return jsonify({
        "message": "Project updated successfully"
    })

@api.route("/projects/<int:id>", methods=["DELETE"])
def delete_project(id):

    project = Project.query.get_or_404(id)

    db.session.delete(project)
    db.session.commit()

    return jsonify({
        "message": "Project deleted successfully"
    })


@api.route("/report/attendance", methods=["GET"])
def attendance_report():

    total = Attendance.query.count()

    present = Attendance.query.filter_by(
        status="Present"
    ).count()

    absent = Attendance.query.filter_by(
        status="Absent"
    ).count()

    return jsonify({
        "total_records": total,
        "present": present,
        "absent": absent
    })

@api.route("/report/leaves", methods=["GET"])
def leave_report():

    total = Leave.query.count()

    approved = Leave.query.filter_by(
        status="Approved"
    ).count()

    pending = Leave.query.filter_by(
        status="Pending"
    ).count()

    rejected = Leave.query.filter_by(
        status="Rejected"
    ).count()

    return jsonify({
        "total_requests": total,
        "approved": approved,
        "pending": pending,
        "rejected": rejected
    })

@api.route("/report/utilization", methods=["GET"])
def utilization_report():

    total_projects = Project.query.count()

    total_employees = Employee.query.count()

    allocated = ResourceAllocation.query.filter_by(
        status="Allocated"
    ).count()

    available = total_employees - allocated

    utilization = 0

    if total_employees > 0:
        utilization = round(
            (allocated / total_employees) * 100,
            2
        )

    return jsonify({
        "total_projects": total_projects,
        "total_employees": total_employees,
        "allocated_employees": allocated,
        "available_employees": available,
        "utilization_percentage": utilization
    })

@api.route("/employees", methods=["GET"])
def get_employees():

    employees = Employee.query.all()

    employee_list = []

    for employee in employees:

        employee_list.append({
            "id": employee.id,
            "employee_id": employee.employee_id,
            "first_name": employee.first_name,
            "last_name": employee.last_name,
            "email": employee.email,
            "department": employee.department,
            "designation": employee.designation,
            "status": employee.status
        })

    return jsonify({
        "count": len(employee_list),
        "employees": employee_list
    })

@api.route("/employees/<int:id>", methods=["GET"])
def get_employee(id):

    employee = Employee.query.get_or_404(id)

    return jsonify({
        "id": employee.id,
        "employee_id": employee.employee_id,
        "first_name": employee.first_name,
        "last_name": employee.last_name,
        "email": employee.email,
        "phone": employee.phone,
        "department": employee.department,
        "designation": employee.designation,
        "status": employee.status
    })
