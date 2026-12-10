"""Run only against isolated in-memory data; no original employee data is used."""
import os
import secrets
import unittest
from unittest.mock import patch

os.environ['SECRET_KEY'] = secrets.token_hex(32)
os.environ['DATABASE_URL'] = 'sqlite:///:memory:'
os.environ['ENABLE_API'] = 'false'

from app import create_app
from config import Config
from extensions import db
from models.user import User
from werkzeug.security import check_password_hash, generate_password_hash


class SetupTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.context = self.app.app_context()
        self.context.push()
        self.client = self.app.test_client()
        self.runner = self.app.test_cli_runner()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        db.engine.dispose()
        self.context.pop()

    def test_setup_admin_and_login(self):
        for _ in range(2):
            self.assertEqual(self.runner.invoke(args=['init-db']).exit_code, 0)
        password = secrets.token_urlsafe(24)
        result = self.runner.invoke(
            args=['create-admin', '--username', 'demo-admin', '--email', 'admin@example.invalid'],
            input=f'{password}\n{password}\n',
        )
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertNotIn(password, result.output)
        user = User.query.one()
        self.assertNotEqual(user.password, password)
        self.assertTrue(check_password_hash(user.password, password))
        response = self.client.post('/login', data={'username': user.username, 'password': password})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith('/admin/'))
        self.assertEqual(self.client.get('/admin/').status_code, 200)
        self.assertEqual(self.client.get('/manager/').status_code, 302)
        self.assertEqual(self.client.get('/employee/').status_code, 302)
        duplicate = self.runner.invoke(
            args=['create-admin', '--username', 'demo-admin', '--email', 'other@example.invalid'],
            input=f'{password}\n{password}\n',
        )
        self.assertNotEqual(duplicate.exit_code, 0)
        self.assertEqual(User.query.count(), 1)

    def test_reject_short_admin_password(self):
        db.create_all()
        short_password = secrets.token_hex(2)
        result = self.runner.invoke(
            args=['create-admin', '--username', 'demo', '--email', 'demo@example.invalid'],
            input=f'{short_password}\n{short_password}\n',
        )
        self.assertNotEqual(result.exit_code, 0)
        self.assertEqual(User.query.count(), 0)

    def test_default_api_disabled_and_public_views(self):
        self.assertEqual(self.client.get('/api/employees').status_code, 404)
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(self.client.get('/login').status_code, 200)
        self.assertEqual(self.client.get('/register').status_code, 302)
        self.assertEqual(self.client.get('/admin/').status_code, 302)
        self.assertFalse(self.app.debug)

    def test_optional_api_permissions(self):
        with patch.object(Config, 'ENABLE_API', True):
            enabled_app = create_app()
        with enabled_app.app_context():
            db.create_all()
        client = enabled_app.test_client()
        self.assertEqual(client.get('/api/employees').status_code, 401)
        for role in ['Employee', 'Manager', 'Admin']:
            with enabled_app.app_context():
                user = User(username=role, email=f'{role}@example.invalid',
                            password=generate_password_hash(secrets.token_urlsafe(24)),
                            role=role, status='Active')
                db.session.add(user)
                db.session.commit()
                user_id = user.id
            with client.session_transaction() as session:
                session['_user_id'] = str(user_id)
                session['_fresh'] = True
            self.assertEqual(client.get('/api/employees').status_code,
                             200 if role == 'Admin' else 403)
            if role == 'Admin':
                with enabled_app.app_context():
                    db.session.get(User, user_id).status = 'Inactive'
                    db.session.commit()
                self.assertEqual(client.get('/api/employees').status_code, 403)
        with enabled_app.app_context():
            db.session.remove()
            db.drop_all()
            db.engine.dispose()

    def test_missing_secret_fails(self):
        with patch.object(Config, 'SECRET_KEY', None):
            with self.assertRaisesRegex(RuntimeError, 'Set SECRET_KEY'):
                create_app()

    def test_all_templates_compile(self):
        for name in self.app.jinja_env.list_templates():
            with self.subTest(template=name):
                self.app.jinja_env.get_template(name)


if __name__ == '__main__':
    unittest.main()
