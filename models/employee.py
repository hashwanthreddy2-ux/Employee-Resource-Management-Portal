from extensions import db


class Employee(db.Model):
    __tablename__ = "employees"

    id = db.Column(db.Integer, primary_key=True)

    employee_id = db.Column(
        db.String(20),
        unique=True,
        nullable=False
    )

    # Link Employee to User
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        unique=True,
        nullable=True
    )

    first_name = db.Column(
        db.String(100),
        nullable=False
    )

    last_name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    phone = db.Column(db.String(20))

    alternate_phone = db.Column(db.String(20))

    date_of_birth = db.Column(db.Date)

    gender = db.Column(db.String(20))

    address = db.Column(db.Text)

    department = db.Column(db.String(100))

    designation = db.Column(db.String(100))

    salary = db.Column(db.Float)

    joining_date = db.Column(db.Date)

    employment_type = db.Column(
        db.String(30),
        default="Full Time"
    )

    # Manager Employee ID
    manager_id = db.Column(
        db.Integer,
        db.ForeignKey("employees.id"),
        nullable=True
    )

    profile_photo = db.Column(db.String(255))

    status = db.Column(
        db.String(20),
        default="Active"
    )

    # -------------------------------
    # Relationships
    # -------------------------------

    user = db.relationship(
        "User",
        back_populates="employee",
        uselist=False
    )

    manager = db.relationship(
        "Employee",
        remote_side=[id],
        backref="team_members"
    )

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __repr__(self):
        return f"<Employee {self.employee_id} - {self.full_name}>"
