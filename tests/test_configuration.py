"""Configuration checks never connect to a MySQL server."""
import io
import os
from pathlib import Path
import secrets
import tempfile
import unittest
from unittest.mock import patch

from dotenv import dotenv_values
from sqlalchemy.engine import make_url

# Prevent any installer's local database or secret from entering test setup.
os.environ['SECRET_KEY'] = secrets.token_hex(32)
os.environ['DATABASE_URL'] = 'sqlite:///:memory:'
os.environ['ENABLE_API'] = 'false'

from config import database_uri
import setup_local


class ConfigurationTests(unittest.TestCase):
    def test_unconfigured_copy_uses_own_sqlite_file(self):
        uri = make_url(database_uri({}))
        self.assertEqual(uri.drivername, 'sqlite')
        self.assertEqual(uri.database, 'portal-demo.db')
        self.assertIsNone(uri.host)
        self.assertIsNone(uri.username)
        self.assertIsNone(uri.password)

    def test_incomplete_mysql_never_uses_implicit_credentials(self):
        with self.assertRaisesRegex(RuntimeError, 'Incomplete MySQL settings'):
            database_uri({'DB_HOST': 'db.example.invalid'})

    def test_own_mysql_settings_and_special_characters_roundtrip(self):
        password = secrets.token_urlsafe(20) + '@:/#%$"\\ ${NOT_A_VARIABLE}'
        values = {'DB_HOST': 'db.example.invalid', 'DB_USERNAME': 'demo-owner',
                  'DB_PASSWORD': password, 'DB_NAME': 'demo_schema', 'DB_PORT': '3307'}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / '.env.local'
            setup_local.write_settings(path, values)
            loaded = dotenv_values(path, interpolate=False)
            self.assertEqual(loaded['DB_PASSWORD'], password)
            uri = database_uri(loaded)
            self.assertEqual(uri.password, password)
            self.assertEqual(uri.host, 'db.example.invalid')
            self.assertEqual(uri.database, 'demo_schema')
            self.assertEqual(uri.port, 3307)
            self.assertEqual(make_url(uri.render_as_string(hide_password=False)).password, password)

    def test_explicit_url_takes_precedence(self):
        self.assertEqual(database_uri({'DATABASE_URL': 'sqlite:///:memory:',
                                       'DB_HOST': 'db.example.invalid'}), 'sqlite:///:memory:')

    def test_invalid_port_rejected(self):
        values = {'DB_HOST': 'db.example.invalid', 'DB_USERNAME': 'demo-owner',
                  'DB_PASSWORD': secrets.token_urlsafe(20), 'DB_NAME': 'demo_schema'}
        for port in ['abc', '0', '65536']:
            with self.subTest(port=port), self.assertRaisesRegex(RuntimeError, 'DB_PORT'):
                database_uri({**values, 'DB_PORT': port})

    def test_setup_preserves_existing_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / '.env.local'
            setup_local.write_settings(path, {'SECRET_KEY': secrets.token_hex(32)})
            before = path.read_bytes()
            with self.assertRaises(FileExistsError):
                setup_local.write_settings(path, {'SECRET_KEY': secrets.token_hex(32)})
            self.assertEqual(path.read_bytes(), before)

    def test_setup_generates_secret_without_printing_it(self):
        with tempfile.TemporaryDirectory() as directory:
            local_script = str(Path(directory) / 'setup_local.py')
            output = io.StringIO()
            with patch.object(setup_local, '__file__', local_script), \
                 patch('builtins.input', return_value='1'), patch('sys.stdout', output):
                self.assertEqual(setup_local.main(), 0)
            values = dotenv_values(Path(directory) / '.env.local', interpolate=False)
            self.assertEqual(len(values['SECRET_KEY']), 64)
            self.assertNotIn(values['SECRET_KEY'], output.getvalue())
            self.assertEqual(values['DATABASE_URL'], 'sqlite:///portal-demo.db')
