"""Create ignored local settings without contacting or changing any database."""
import getpass
import json
from pathlib import Path
import secrets


def write_settings(destination, settings):
    """Create a new local file exclusively; never replace an existing secret."""
    with Path(destination).open('x', encoding='utf-8', newline='\n') as stream:
        stream.write('# Private local configuration. Do not commit or share this file.\n')
        for key, value in settings.items():
            stream.write(f'{key}={json.dumps(str(value), ensure_ascii=False)}\n')


def required_input(label, hidden=False):
    while True:
        value = getpass.getpass(label) if hidden else input(label).strip()
        if value:
            return value
        print('Please enter a value.')


def main():
    destination = Path(__file__).with_name('.env.local')
    if destination.exists():
        print('.env.local already exists; no settings were changed. Edit it locally if needed.')
        return 1
    choice = input('Database: [1] SQLite local demo, [2] Your MySQL database (default 1): ').strip() or '1'
    if choice not in {'1', '2'}:
        print('Please run setup again and select 1 or 2.')
        return 1
    settings = {'SECRET_KEY': secrets.token_hex(32), 'ENABLE_API': 'false'}
    if choice == '1':
        settings['DATABASE_URL'] = 'sqlite:///portal-demo.db'
    else:
        print('Use a database and dedicated account you created on your own MySQL server.')
        settings['DB_HOST'] = required_input('Your MySQL host: ')
        settings['DB_NAME'] = required_input('Your database name: ')
        settings['DB_USERNAME'] = required_input('Your database username: ')
        port = input('Your MySQL port (default 3306): ').strip() or '3306'
        if not port.isdigit() or not 1 <= int(port) <= 65535:
            print('Port must be a number between 1 and 65535. No file was written.')
            return 1
        settings['DB_PORT'] = port
        settings['DB_PASSWORD'] = required_input('Your database password (hidden): ', hidden=True)
    try:
        write_settings(destination, settings)
    except FileExistsError:
        print('.env.local already exists; no settings were changed.')
        return 1
    print('Created private .env.local with a fresh session secret. No database connection was made.')
    print('Next: python -m flask --app app init-db')
    print('Then: python -m flask --app app create-admin')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
