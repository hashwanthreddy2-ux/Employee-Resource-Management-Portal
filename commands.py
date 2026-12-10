"""Explicit local setup commands; no seeded accounts or shared passwords."""
import click
from sqlalchemy import or_
from werkzeug.security import generate_password_hash

from extensions import db
from models.user import User


def register_commands(app):
    @app.cli.command("init-db")
    def init_db():
        """Create missing tables in the configured database."""
        db.create_all()
        click.echo("Database tables initialized.")

    @app.cli.command("create-admin")
    @click.option("--username", prompt=True)
    @click.option("--email", prompt=True)
    @click.password_option()
    def create_admin(username, email, password):
        """Create an administrator using a password entered privately."""
        if not username.strip() or not email.strip():
            raise click.ClickException("Username and email must not be blank.")
        if len(password) < 12:
            raise click.ClickException("Use a password of at least 12 characters.")
        if User.query.filter(or_(User.username == username, User.email == email)).first():
            raise click.ClickException("That username or email already exists.")
        db.session.add(User(
            username=username, email=email,
            password=generate_password_hash(password, method="pbkdf2:sha256"),
            role="Admin", status="Active",
        ))
        db.session.commit()
        click.echo("Administrator created.")
