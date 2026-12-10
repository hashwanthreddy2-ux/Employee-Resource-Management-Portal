"""Local configuration with no author database connection or shared secrets."""
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.engine import URL

# Preserve literal password characters; process environment takes precedence.
load_dotenv(Path(__file__).with_name('.env.local'), override=False, interpolate=False)


def database_uri(settings=None):
    """Use an explicit URL, complete owner-supplied MySQL settings, or SQLite."""
    settings = os.environ if settings is None else settings
    if settings.get('DATABASE_URL'):
        return settings['DATABASE_URL']
    mysql_fields = ('DB_HOST', 'DB_PORT', 'DB_USERNAME', 'DB_PASSWORD', 'DB_NAME')
    if not any(settings.get(key) for key in mysql_fields):
        return 'sqlite:///portal-demo.db'
    required = ('DB_HOST', 'DB_USERNAME', 'DB_PASSWORD', 'DB_NAME')
    missing = [key for key in required if not settings.get(key)]
    if missing:
        raise RuntimeError('Incomplete MySQL settings. Supply: ' + ', '.join(missing))
    try:
        port = int(settings.get('DB_PORT') or '3306')
    except ValueError:
        raise RuntimeError('DB_PORT must be a number between 1 and 65535.') from None
    if not 1 <= port <= 65535:
        raise RuntimeError('DB_PORT must be a number between 1 and 65535.')
    return URL.create(
        'mysql+pymysql',
        username=settings['DB_USERNAME'], password=settings['DB_PASSWORD'],
        host=settings['DB_HOST'], port=port, database=settings['DB_NAME'],
        query={'charset': 'utf8mb4'},
    )


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY')
    SQLALCHEMY_DATABASE_URI = database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    ENABLE_API = os.environ.get('ENABLE_API', 'false').lower() == 'true'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
