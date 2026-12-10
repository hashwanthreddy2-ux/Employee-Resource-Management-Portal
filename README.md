# Employee Resource Management Portal

A Flask web application for managing employees, departments, attendance, leave, skills, projects, and project staffing. Separate Admin, Manager, and Employee views bring workforce records and resource planning into one portal.

## Features

| Role | Implemented workflows |
| --- | --- |
| **Admin** | Manage departments and employees; create employee login accounts; maintain attendance and leave records; manage skills, employee skills, projects, required project skills, and resource allocations; view staffing recommendations. |
| **Manager** | View team members and project details; allocate and release employees; review team attendance and leave requests; approve or reject leave; record personal check-in and check-out. |
| **Employee** | View a personal profile and assigned projects; maintain skills; check in and out; view attendance; submit and track leave requests. |

Additional functionality includes search and filtering on several management screens, dashboard charts, allocation percentages, and an optional JSON API for employee/project records and summary reports.

Staffing recommendations are **rule-based**. The administrator view combines matching skill ratings, experience, and remaining allocation capacity. The manager view weights skill coverage, ratings, and availability. There is no trained machine-learning model, and a recommendation does not automatically allocate an employee.

## Technology

- **Backend:** Python, Flask 3.1.3, Flask-SQLAlchemy 3.1.1, SQLAlchemy 2.0.51.
- **Authentication:** Flask-Login 0.6.3; account passwords use Werkzeug password hashing. Flask-Bcrypt 1.0.1 is retained from the original application, although the login workflow uses Werkzeug.
- **Database:** MySQL through PyMySQL 1.2.0; SQLite is available for a local demonstration through `DATABASE_URL`.
- **Frontend:** Jinja templates, Bootstrap 5.3.3, Bootstrap Icons 1.11.3, Font Awesome 6.7.2, Chart.js, and custom CSS. Third-party frontend assets load from CDNs and require internet access.

Direct Python dependencies are pinned in `requirements.txt` using the versions recovered from the original archive's environment metadata. Transitive dependencies are resolved by pip. There is no Node.js build step.

## Project structure

```text
.
├── app.py                 # Application factory and blueprint registration
├── commands.py            # Database initialization and administrator setup
├── config.py              # Environment-based configuration
├── decorators.py          # Role checks for HTML views
├── extensions.py          # Database, login, and bcrypt extensions
├── models/                # SQLAlchemy models and relationships
├── routes/                # Authentication, role views, management, and API routes
├── static/css/            # Custom styles
├── templates/             # Admin, Manager, Employee, and shared Jinja views
├── tests/                 # Setup and access-control smoke tests
├── .env.example           # Configuration reference; contains placeholders only
└── requirements.txt
```

The data model includes users, employees, departments, attendance, leave requests, skills, employee skills, projects, project skill requirements, and resource allocations. An employee skill request model is also present, but its review workflow is not connected to the current UI.

## Local setup

Use Python 3.14 for the environment closest to the supplied project. Run the following commands from the repository root.

### 1. Clone and install

```sh
git clone https://github.com/hashwanthreddy2-ux/Employee-Resource-Management-Portal.git
cd Employee-Resource-Management-Portal
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```sh
# macOS / Linux
source .venv/bin/activate
```

```sh
python -m pip install -r requirements.txt
```

### 2. Configure a local database

The application reads **process environment variables**. `.env.example` is a reference; copying it to `.env` alone does not load those settings.

For a quick local SQLite demonstration, set these variables in the same terminal used to start Flask:

```powershell
# Windows PowerShell
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
$env:DATABASE_URL = "sqlite:///employee_portal.db"
```

```sh
# macOS / Linux
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export DATABASE_URL="sqlite:///employee_portal.db"
```

SQLite stores this file under Flask's ignored `instance/` directory. Keep the same secret for a persistent environment; generating a new one invalidates existing login sessions.

For the original **MySQL** configuration, create an empty database and a dedicated local database user using your MySQL administration tool. Give that user the permissions needed to create and use the application's tables in that database. Leave `DATABASE_URL` unset and export the following settings using your own local credentials:

| Variable | Purpose / default |
| --- | --- |
| `SECRET_KEY` | Required random Flask session signing secret; no built-in default. |
| `DATABASE_URL` | Optional SQLAlchemy database URL; overrides all `DB_*` settings. |
| `DB_USERNAME` | MySQL username; defaults to `employee_portal`. |
| `DB_PASSWORD` | Your MySQL user's password; no password is bundled. |
| `DB_HOST` | Defaults to `localhost`. |
| `DB_PORT` | Defaults to `3306`. |
| `DB_NAME` | Defaults to `employee_portal`. The database itself must already exist. |
| `ENABLE_API` | Defaults to `false`; set to `true` to register the optional API. |

With `DB_*` settings, SQLAlchemy handles special characters in credentials. If you supply a complete URL yourself, encode any reserved characters correctly. Never commit a real password, connection URL, `.env` file, or session secret.

### 3. Initialize and create your administrator

```sh
python -m flask --app app init-db
python -m flask --app app create-admin
```

The administrator command prompts for a username, email, and a hidden, confirmed password of at least 12 characters. It stores a password hash and refuses duplicate usernames or emails. No default account or shared password is shipped.

`init-db` creates missing tables; it does not create a MySQL database or migrate an existing schema. Application import/startup does not query or create tables.

### 4. Start the application

```sh
python -m flask --app app run
```

Open **http://127.0.0.1:5000/login** and sign in with the administrator you created. Add departments, then create Manager and Employee accounts through **Add Employee**. Manager and Employee views require an associated employee record, which that form creates. Add skills and projects before assigning project skill requirements and allocations.

This command runs Flask's local development server with debug mode off. Public repository availability does not deploy or host the application.

## Optional JSON API

Set `ENABLE_API=true` before starting the application. Every API endpoint requires an active **Admin** account signed in through the normal login session. Unauthenticated requests receive `401`; non-admin or inactive users receive `403`. The API is disabled by default.

| Endpoint | Methods | Purpose |
| --- | --- | --- |
| `/api/` | GET | API status |
| `/api/employees` | GET, POST | List or create employee records |
| `/api/employees/<id>` | GET, PUT, DELETE | Read, update, or delete an employee record |
| `/api/projects` | GET, POST | List or create projects |
| `/api/projects/<id>` | GET, PUT, DELETE | Read, update, or delete a project |
| `/api/report/attendance` | GET | Attendance counts |
| `/api/report/leaves` | GET | Leave status counts |
| `/api/report/utilization` | GET | Allocation summary |

API employee creation creates an employee record only; use the Admin UI when a linked login account is needed. The utilization report counts active allocation rows rather than distinct employees, so multiple allocations per employee can distort that summary.

## Verification

```sh
python -m unittest discover -s tests -v
python -m pip check
```

The tests use an isolated in-memory SQLite database and temporary credentials. They cover initial setup, administrator creation, password hashing, login, role access, API gating, and template compilation. They do not validate all business workflows or replace a MySQL integration test.

## Current limitations

This is a development/portfolio project. Before using real employee information in a hosted deployment, address the existing application gaps:

- Forms and state-changing routes do not yet have CSRF protection; some actions use GET requests.
- Several manager actions need stronger server-side checks that the target employee, allocation, leave request, or project belongs to that manager's scope.
- Input validation, transaction error handling, pagination, and automated business-workflow coverage are incomplete.
- There is no password-reset flow, login rate limiting, schema migration system, or completed public registration flow.
- Recommendation scores are heuristics and do not fully enforce every project requirement, such as mandatory skills and minimum ratings.

For deployment, also configure HTTPS, secure cookies, an appropriate WSGI server, and operational backups. Keep actual employee records, database files, and uploads outside version control.

## Publication cleanup

The public source omits the bundled virtual environment, Python bytecode caches, the fixed-password hashing helper, and unused empty database/utility/JavaScript/registration placeholders. The original archive contained no populated database or employee export files.

Hard-coded configuration credentials were replaced with environment variables. Database creation is now explicit, the first administrator is created locally, startup debug output and forced debug mode were removed, and the optional API has an administrator access check. The empty registration route now redirects to login. The original business features and templates are otherwise retained.
