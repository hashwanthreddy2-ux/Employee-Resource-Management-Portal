# Connect your own database

This project contains no connection to the author's database. The checked-in files contain application structure only. Every installation creates its own secret, administrator account, and empty database tables.

## Option A: quick local demo

After installing `requirements.txt`, run these commands from the repository root:

```sh
python setup_local.py
python -m flask --app app init-db
python -m flask --app app create-admin
python -m flask --app app run
```

Choose option **1** in the setup helper. It configures a new SQLite database at `instance/portal-demo.db` on your machine. Open `http://127.0.0.1:5000/login` and use the administrator you created. No MySQL server is needed for this option.

## Option B: your MySQL server

1. Use a MySQL server you control. In its administration tool, create an empty database with the name you choose and the `utf8mb4` character set. Do not select an existing company/employee database for a first trial.
2. Create a dedicated database account with your own password. Permit that account to connect from the machine running the application. On this database only, table initialization needs `CREATE`, `INDEX`, and `REFERENCES`, and normal app use needs `SELECT`, `INSERT`, `UPDATE`, and `DELETE`. Use the provider's connection details for a hosted database, and its required TLS settings where applicable.
3. Run `python setup_local.py`, choose **2**, and enter your host, database name, username, port, and password. The password prompt is hidden. The helper saves these values only in your ignored `.env.local` file and creates a fresh random session secret.
4. Run `python -m flask --app app init-db`. This creates all missing tables using the models. It does not create the MySQL database itself, load sample employees, or modify existing table definitions.
5. Run `python -m flask --app app create-admin`, choose your own login credentials, then run `python -m flask --app app run` and open the login page.

Existing `.env.local` files are not overwritten. To change databases later, edit your private `.env.local`, remove any `DATABASE_URL` setting if switching to separate `DB_*` fields, and restart the app. Shell environment variables override the file; clear conflicting old settings in that terminal. Do not copy any previous developer's connection settings.

The default configuration supports SQLite and MySQL. MySQL network reachability, server permissions, and provider TLS requirements depend on your own server. For a complete URL, use SQLAlchemy's `mysql+pymysql` format and percent-encode special characters; the setup helper's separate fields handle password characters for you. Application import and the setup helper do not establish a database connection. Table initialization and requests that query records do.

## Empty schema and model structure

[schema.sql](schema.sql) contains MySQL `CREATE TABLE` statements generated from the models. It contains no `CREATE USER`, `USE`, connection URL, password, data rows, or employee records. The recommended installation uses `init-db`; alternatively, select your own empty database in your MySQL tool and import this schema. Do not import it after tables have already been created.

The models in [`models/`](../models/) are the authoritative schema. `init-db` creates missing tables but is not a migration tool; changes to existing tables need a deliberate migration.

### `departments`

| Column | MySQL type | Constraints |
| --- | --- | --- |
| `id` | `INTEGER` | Primary key; generated integer ID; Required |
| `department_code` | `VARCHAR(20)` | Required; Unique |
| `department_name` | `VARCHAR(100)` | Required; Unique |
| `department_head` | `VARCHAR(100)` | Optional |
| `description` | `TEXT` | Optional |
| `status` | `VARCHAR(20)` | Optional |

### `projects`

| Column | MySQL type | Constraints |
| --- | --- | --- |
| `id` | `INTEGER` | Primary key; generated integer ID; Required |
| `project_code` | `VARCHAR(20)` | Required; Unique |
| `project_name` | `VARCHAR(150)` | Required |
| `client_name` | `VARCHAR(150)` | Required |
| `project_type` | `VARCHAR(50)` | Optional |
| `required_team_size` | `INTEGER` | Optional |
| `current_team_size` | `INTEGER` | Optional |
| `project_manager` | `VARCHAR(100)` | Optional |
| `description` | `TEXT` | Optional |
| `start_date` | `DATE` | Optional |
| `end_date` | `DATE` | Optional |
| `priority` | `VARCHAR(20)` | Optional |
| `status` | `VARCHAR(20)` | Optional |
| `created_at` | `DATETIME` | Optional |

### `skills`

| Column | MySQL type | Constraints |
| --- | --- | --- |
| `id` | `INTEGER` | Primary key; generated integer ID; Required |
| `skill_name` | `VARCHAR(100)` | Required; Unique |
| `category` | `VARCHAR(100)` | Required |
| `description` | `TEXT` | Optional |
| `status` | `VARCHAR(20)` | Optional |
| `created_at` | `DATETIME` | Optional |

### `users`

| Column | MySQL type | Constraints |
| --- | --- | --- |
| `id` | `INTEGER` | Primary key; generated integer ID; Required |
| `username` | `VARCHAR(100)` | Required; Unique |
| `email` | `VARCHAR(120)` | Required; Unique |
| `password` | `VARCHAR(255)` | Required |
| `role` | `VARCHAR(20)` | Required |
| `status` | `VARCHAR(20)` | Optional |
| `created_at` | `DATETIME` | Optional |
| `last_login` | `DATETIME` | Optional |

### `employees`

| Column | MySQL type | Constraints |
| --- | --- | --- |
| `id` | `INTEGER` | Primary key; generated integer ID; Required |
| `employee_id` | `VARCHAR(20)` | Required; Unique |
| `user_id` | `INTEGER` | Unique; References `users.id` |
| `first_name` | `VARCHAR(100)` | Required |
| `last_name` | `VARCHAR(100)` | Required |
| `email` | `VARCHAR(120)` | Required; Unique |
| `phone` | `VARCHAR(20)` | Optional |
| `alternate_phone` | `VARCHAR(20)` | Optional |
| `date_of_birth` | `DATE` | Optional |
| `gender` | `VARCHAR(20)` | Optional |
| `address` | `TEXT` | Optional |
| `department` | `VARCHAR(100)` | Optional |
| `designation` | `VARCHAR(100)` | Optional |
| `salary` | `FLOAT` | Optional |
| `joining_date` | `DATE` | Optional |
| `employment_type` | `VARCHAR(30)` | Optional |
| `manager_id` | `INTEGER` | References `employees.id` |
| `profile_photo` | `VARCHAR(255)` | Optional |
| `status` | `VARCHAR(20)` | Optional |

### `project_required_skills`

| Column | MySQL type | Constraints |
| --- | --- | --- |
| `id` | `INTEGER` | Primary key; generated integer ID; Required |
| `project_id` | `INTEGER` | Required; References `projects.id` |
| `skill_id` | `INTEGER` | Required; References `skills.id` |
| `minimum_rating` | `INTEGER` | Optional |
| `mandatory` | `VARCHAR(10)` | Optional |

### `attendance`

| Column | MySQL type | Constraints |
| --- | --- | --- |
| `id` | `INTEGER` | Primary key; generated integer ID; Required |
| `employee_id` | `INTEGER` | Required; References `employees.id` |
| `date` | `DATE` | Optional |
| `check_in` | `TIME` | Optional |
| `check_out` | `TIME` | Optional |
| `status` | `VARCHAR(20)` | Optional |
| `remarks` | `VARCHAR(200)` | Optional |

### `employee_skill_requests`

| Column | MySQL type | Constraints |
| --- | --- | --- |
| `id` | `INTEGER` | Primary key; generated integer ID; Required |
| `employee_id` | `INTEGER` | Required; References `employees.id` |
| `skill_id` | `INTEGER` | Required; References `skills.id` |
| `proficiency` | `VARCHAR(20)` | Optional |
| `skill_rating` | `INTEGER` | Optional |
| `experience_years` | `FLOAT` | Optional |
| `certified` | `VARCHAR(10)` | Optional |
| `remarks` | `VARCHAR(255)` | Optional |
| `request_type` | `VARCHAR(20)` | Optional |
| `status` | `VARCHAR(20)` | Optional |
| `manager_remarks` | `VARCHAR(255)` | Optional |
| `requested_at` | `DATETIME` | Optional |
| `reviewed_at` | `DATETIME` | Optional |

### `employee_skills`

| Column | MySQL type | Constraints |
| --- | --- | --- |
| `id` | `INTEGER` | Primary key; generated integer ID; Required |
| `employee_id` | `INTEGER` | Required; References `employees.id` |
| `skill_id` | `INTEGER` | Required; References `skills.id` |
| `proficiency` | `VARCHAR(20)` | Required |
| `skill_rating` | `INTEGER` | Optional |
| `certified` | `VARCHAR(10)` | Optional |
| `experience_years` | `FLOAT` | Optional |
| `last_used` | `DATE` | Optional |
| `status` | `VARCHAR(20)` | Optional |
| `remarks` | `VARCHAR(255)` | Optional |
| `created_at` | `DATETIME` | Optional |

### `leave_requests`

| Column | MySQL type | Constraints |
| --- | --- | --- |
| `id` | `INTEGER` | Primary key; generated integer ID; Required |
| `employee_id` | `INTEGER` | Required; References `employees.id` |
| `leave_type` | `VARCHAR(50)` | Required |
| `start_date` | `DATE` | Required |
| `end_date` | `DATE` | Required |
| `reason` | `TEXT` | Optional |
| `status` | `VARCHAR(20)` | Optional |

### `resource_allocations`

| Column | MySQL type | Constraints |
| --- | --- | --- |
| `id` | `INTEGER` | Primary key; generated integer ID; Required |
| `employee_id` | `INTEGER` | Required; References `employees.id` |
| `project_id` | `INTEGER` | Required; References `projects.id` |
| `allocation_percentage` | `INTEGER` | Required |
| `role` | `VARCHAR(100)` | Optional |
| `allocation_start` | `DATE` | Optional |
| `allocation_end` | `DATE` | Optional |
| `status` | `VARCHAR(20)` | Optional |
| `created_at` | `DATETIME` | Optional |

Defaults such as statuses and timestamps are mostly assigned by the Python models, not by MySQL server defaults. Create records through the application to apply those defaults. Department names and project-manager names are stored as text in some models, so they are not all enforced as foreign keys. The employee skill request table is present even though its review UI is not yet wired up.

## Troubleshooting

- **Missing secret:** run `python setup_local.py`, or put a newly generated `SECRET_KEY` in `.env.local`.
- **Incomplete MySQL settings:** fill in all of `DB_HOST`, `DB_NAME`, `DB_USERNAME`, and `DB_PASSWORD`; partial settings are rejected instead of falling back to another account.
- **Unknown database:** create the database on your server first, using exactly the name in your local settings.
- **Access denied:** check your own username/password and the server account's allowed client host and permissions.
- **Connection refused / timeout:** check the hostname, port, running MySQL service, network rules, and hosted-provider connection requirements.
- **Missing tables:** run `init-db` against the intended database before logging in.
- **Wrong database after changing settings:** remove a stale `DATABASE_URL` and conflicting shell variables, then restart the app.

Keep `.env.local`, `instance/`, uploads, backups, and data exports private. They are covered by `.gitignore`. Only this reviewed `database/schema.sql` is exempted from the SQL-dump ignore rule.
