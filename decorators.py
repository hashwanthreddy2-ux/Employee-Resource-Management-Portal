from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):

        if not current_user.is_authenticated:
            flash("Please login first.", "danger")
            return redirect(url_for("auth.login"))

        if current_user.role != "Admin":
            flash("Access denied!", "danger")
            return redirect(url_for("auth.login"))

        return f(*args, **kwargs)

    return decorated_function


def manager_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):

        if not current_user.is_authenticated:
            flash("Please login first.", "danger")
            return redirect(url_for("auth.login"))

        if current_user.role != "Manager":
            flash("Access denied!", "danger")
            return redirect(url_for("auth.login"))

        return f(*args, **kwargs)

    return decorated_function


def employee_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):

        if not current_user.is_authenticated:
            flash("Please login first.", "danger")
            return redirect(url_for("auth.login"))

        if current_user.role != "Employee":
            flash("Access denied!", "danger")
            return redirect(url_for("auth.login"))

        return f(*args, **kwargs)

    return decorated_function
