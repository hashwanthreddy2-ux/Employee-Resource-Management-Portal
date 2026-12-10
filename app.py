from flask import Flask

from commands import register_commands

from config import Config
from extensions import db, bcrypt, login_manager

from models.user import User
from models.employee import Employee
from models.department import Department
from models.user import User
from models.attendance import Attendance
from models.leave import Leave
from models.skill import Skill
from models.employee_skill import EmployeeSkill
from models.project import Project
from models.resource_allocation import ResourceAllocation
from models.project_required_skill import ProjectRequiredSkill

from routes.auth import auth
from routes.admin import admin
from routes.manager import manager
from routes.employee import employee
from routes.skill import skill
from routes.employee_skill import employee_skill
from routes.project import project
from routes.resource_allocation import resource_allocation
from routes.project_skill import project_skill
from routes.recommendation import recommendation
from routes.api import api


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)
    if not app.config["SECRET_KEY"]:
        raise RuntimeError("Set SECRET_KEY to a randomly generated value before starting.")

    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)

    login_manager.login_view = "auth.login"

    app.register_blueprint(auth)
    app.register_blueprint(admin, url_prefix="/admin")
    app.register_blueprint(manager, url_prefix="/manager")
    app.register_blueprint(employee, url_prefix="/employee")
    app.register_blueprint(skill, url_prefix="/admin/skills")
    app.register_blueprint(employee_skill,url_prefix="/admin/employee-skills")
    app.register_blueprint(project,url_prefix="/admin/projects")
    app.register_blueprint(resource_allocation,url_prefix="/admin/resource-allocation")
    app.register_blueprint(project_skill,url_prefix="/admin/project-skills")
    app.register_blueprint(recommendation,url_prefix="/admin/recommendations")
    if app.config["ENABLE_API"]:
        app.register_blueprint(api)
    register_commands(app)

    @app.route("/")
    def home():
        return """
        <h1>Employee Resource Management System</h1>
        <a href="/login">Login</a>
        """

    return app


app = create_app()

if __name__ == "__main__":
    app.run()
