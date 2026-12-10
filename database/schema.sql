-- MySQL table structure only. Generated from the SQLAlchemy models.
-- No connection settings, database selection, users, or data are included.
-- Select your OWN empty database before importing.

CREATE TABLE departments (
	id INTEGER NOT NULL AUTO_INCREMENT,
	department_code VARCHAR(20) NOT NULL,
	department_name VARCHAR(100) NOT NULL,
	department_head VARCHAR(100),
	description TEXT,
	status VARCHAR(20),
	PRIMARY KEY (id),
	UNIQUE (department_code),
	UNIQUE (department_name)
);

CREATE TABLE projects (
	id INTEGER NOT NULL AUTO_INCREMENT,
	project_code VARCHAR(20) NOT NULL,
	project_name VARCHAR(150) NOT NULL,
	client_name VARCHAR(150) NOT NULL,
	project_type VARCHAR(50),
	required_team_size INTEGER,
	current_team_size INTEGER,
	project_manager VARCHAR(100),
	description TEXT,
	start_date DATE,
	end_date DATE,
	priority VARCHAR(20),
	status VARCHAR(20),
	created_at DATETIME,
	PRIMARY KEY (id),
	UNIQUE (project_code)
);

CREATE TABLE skills (
	id INTEGER NOT NULL AUTO_INCREMENT,
	skill_name VARCHAR(100) NOT NULL,
	category VARCHAR(100) NOT NULL,
	description TEXT,
	status VARCHAR(20),
	created_at DATETIME,
	PRIMARY KEY (id),
	UNIQUE (skill_name)
);

CREATE TABLE users (
	id INTEGER NOT NULL AUTO_INCREMENT,
	username VARCHAR(100) NOT NULL,
	email VARCHAR(120) NOT NULL,
	password VARCHAR(255) NOT NULL,
	`role` VARCHAR(20) NOT NULL,
	status VARCHAR(20),
	created_at DATETIME,
	last_login DATETIME,
	PRIMARY KEY (id),
	UNIQUE (username),
	UNIQUE (email)
);

CREATE TABLE employees (
	id INTEGER NOT NULL AUTO_INCREMENT,
	employee_id VARCHAR(20) NOT NULL,
	user_id INTEGER,
	first_name VARCHAR(100) NOT NULL,
	last_name VARCHAR(100) NOT NULL,
	email VARCHAR(120) NOT NULL,
	phone VARCHAR(20),
	alternate_phone VARCHAR(20),
	date_of_birth DATE,
	gender VARCHAR(20),
	address TEXT,
	department VARCHAR(100),
	designation VARCHAR(100),
	salary FLOAT,
	joining_date DATE,
	employment_type VARCHAR(30),
	manager_id INTEGER,
	profile_photo VARCHAR(255),
	status VARCHAR(20),
	PRIMARY KEY (id),
	UNIQUE (employee_id),
	UNIQUE (user_id),
	FOREIGN KEY(user_id) REFERENCES users (id),
	UNIQUE (email),
	FOREIGN KEY(manager_id) REFERENCES employees (id)
);

CREATE TABLE project_required_skills (
	id INTEGER NOT NULL AUTO_INCREMENT,
	project_id INTEGER NOT NULL,
	skill_id INTEGER NOT NULL,
	minimum_rating INTEGER,
	mandatory VARCHAR(10),
	PRIMARY KEY (id),
	FOREIGN KEY(project_id) REFERENCES projects (id),
	FOREIGN KEY(skill_id) REFERENCES skills (id)
);

CREATE TABLE attendance (
	id INTEGER NOT NULL AUTO_INCREMENT,
	employee_id INTEGER NOT NULL,
	date DATE,
	check_in TIME,
	check_out TIME,
	status VARCHAR(20),
	remarks VARCHAR(200),
	PRIMARY KEY (id),
	FOREIGN KEY(employee_id) REFERENCES employees (id)
);

CREATE TABLE employee_skill_requests (
	id INTEGER NOT NULL AUTO_INCREMENT,
	employee_id INTEGER NOT NULL,
	skill_id INTEGER NOT NULL,
	proficiency VARCHAR(20),
	skill_rating INTEGER,
	experience_years FLOAT,
	certified VARCHAR(10),
	remarks VARCHAR(255),
	request_type VARCHAR(20),
	status VARCHAR(20),
	manager_remarks VARCHAR(255),
	requested_at DATETIME,
	reviewed_at DATETIME,
	PRIMARY KEY (id),
	FOREIGN KEY(employee_id) REFERENCES employees (id),
	FOREIGN KEY(skill_id) REFERENCES skills (id)
);

CREATE TABLE employee_skills (
	id INTEGER NOT NULL AUTO_INCREMENT,
	employee_id INTEGER NOT NULL,
	skill_id INTEGER NOT NULL,
	proficiency VARCHAR(20) NOT NULL,
	skill_rating INTEGER,
	certified VARCHAR(10),
	experience_years FLOAT,
	last_used DATE,
	status VARCHAR(20),
	remarks VARCHAR(255),
	created_at DATETIME,
	PRIMARY KEY (id),
	FOREIGN KEY(employee_id) REFERENCES employees (id),
	FOREIGN KEY(skill_id) REFERENCES skills (id)
);

CREATE TABLE leave_requests (
	id INTEGER NOT NULL AUTO_INCREMENT,
	employee_id INTEGER NOT NULL,
	leave_type VARCHAR(50) NOT NULL,
	start_date DATE NOT NULL,
	end_date DATE NOT NULL,
	reason TEXT,
	status VARCHAR(20),
	PRIMARY KEY (id),
	FOREIGN KEY(employee_id) REFERENCES employees (id)
);

CREATE TABLE resource_allocations (
	id INTEGER NOT NULL AUTO_INCREMENT,
	employee_id INTEGER NOT NULL,
	project_id INTEGER NOT NULL,
	allocation_percentage INTEGER NOT NULL,
	`role` VARCHAR(100),
	allocation_start DATE,
	allocation_end DATE,
	status VARCHAR(20),
	created_at DATETIME,
	PRIMARY KEY (id),
	FOREIGN KEY(employee_id) REFERENCES employees (id),
	FOREIGN KEY(project_id) REFERENCES projects (id)
);
