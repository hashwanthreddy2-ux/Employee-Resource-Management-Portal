from flask import Blueprint, render_template, request
from flask_login import login_required
from sqlalchemy import func

from decorators import admin_required
from extensions import db

from models.project import Project
from models.employee import Employee
from models.employee_skill import EmployeeSkill
from models.project_required_skill import ProjectRequiredSkill
from models.resource_allocation import ResourceAllocation

recommendation = Blueprint(
    "recommendation",
    __name__
)


@recommendation.route("/", methods=["GET"])
@login_required
@admin_required
def recommendations():

    projects = Project.query.filter(
        Project.status != "Completed"
    ).all()

    selected_project = None
    recommendations = []

    project_id = request.args.get("project_id")

    if project_id:

        selected_project = Project.query.get(project_id)

        required_skills = ProjectRequiredSkill.query.filter_by(
            project_id=project_id
        ).all()

        employees = Employee.query.filter_by(
            status="Active"
        ).all()

        for employee in employees:

            score = 0

            matched = 0

            for req in required_skills:

                emp_skill = EmployeeSkill.query.filter_by(

                    employee_id=employee.id,

                    skill_id=req.skill_id

                ).first()

                if emp_skill:

                    matched += 1

                    score += emp_skill.skill_rating * 10

                    score += int(emp_skill.experience_years * 2)

            allocation = db.session.query(

                func.coalesce(

                    func.sum(
                        ResourceAllocation.allocation_percentage
                    ),
                    0

                )

            ).filter(

                ResourceAllocation.employee_id == employee.id,

                ResourceAllocation.status == "Allocated"

            ).scalar()

            availability = 100 - allocation

            score += availability

            recommendations.append({

                "employee": employee,

                "matched": matched,

                "availability": availability,

                "score": score

            })

        recommendations.sort(

            key=lambda x: x["score"],

            reverse=True

        )

    return render_template(

        "admin/recommendations.html",

        projects=projects,

        selected_project=selected_project,

        recommendations=recommendations

    )
