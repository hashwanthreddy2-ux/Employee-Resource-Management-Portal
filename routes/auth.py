from datetime import datetime

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user

from werkzeug.security import check_password_hash

from extensions import db
from models.user import User

auth = Blueprint("auth", __name__)


@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        user = User.query.filter_by(username=username).first()

        if not user:
            flash("User not found.", "danger")
            return render_template("auth/login.html")

        # Check account status
        if user.status and user.status.lower() != "active":
            flash("Your account is inactive. Please contact the administrator.", "warning")
            return render_template("auth/login.html")

        # Password check
        if not check_password_hash(user.password, password):
            flash("Incorrect Password.", "danger")
            return render_template("auth/login.html")

        # Login
        login_user(user)

        # Update last login
        user.last_login = datetime.utcnow()
        db.session.commit()

        flash(f"Welcome {user.username}!", "success")

        # Role-based redirect
        if user.role == "Admin":
            return redirect(url_for("admin.dashboard"))

        elif user.role == "Manager":
            return redirect(url_for("manager.dashboard"))

        elif user.role == "Employee":
            return redirect(url_for("employee.dashboard"))

        flash("Invalid role assigned.", "danger")
        logout_user()
        return redirect(url_for("auth.login"))

    return render_template("auth/login.html")


@auth.route("/register")
def register():
    return redirect(url_for("auth.login"))


@auth.route("/logout")
def logout():
    logout_user()
    flash("Logged out successfully!", "success")
    return redirect(url_for("auth.login"))
