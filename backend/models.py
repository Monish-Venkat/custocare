from datetime import datetime
import secrets

from flask_bcrypt import Bcrypt
from sqlalchemy import UniqueConstraint

from .database import db


bcrypt = Bcrypt()


def _generate_company_code() -> str:
    return secrets.token_hex(4)


class Company(db.Model):
    __tablename__ = "companies"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    owner_email = db.Column(db.String(120), nullable=False, unique=True)
    owner_password_hash = db.Column(db.String(255), nullable=False)
    code = db.Column(db.String(16), unique=True, default=_generate_company_code)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    service_groups = db.relationship("ServiceGroup", backref="company", lazy=True)
    employees = db.relationship("Employee", backref="company", lazy=True)


class ServiceGroup(db.Model):
    __tablename__ = "service_groups"
    __table_args__ = (UniqueConstraint("company_id", "name", name="uq_group_company_name"),)

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    description = db.Column(db.String(255))
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False)

    employees = db.relationship("Employee", backref="service_group", lazy=True)
    issues = db.relationship("Issue", backref="service_group", lazy=True)


class Employee(db.Model):
    __tablename__ = "employees"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(32), nullable=False, default="agent")
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False)
    service_group_id = db.Column(db.Integer, db.ForeignKey("service_groups.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (UniqueConstraint("company_id", "email", name="uq_company_employee_email"),)

    def set_password(self, password: str) -> None:
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.check_password_hash(self.password_hash, password)


class Issue(db.Model):
    __tablename__ = "issues"

    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(120))
    customer_contact = db.Column(db.String(120))
    channel = db.Column(db.String(32), default="web")
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(32), default="open")
    classification_source = db.Column(db.String(32), default="ollama")
    confidence = db.Column(db.Float, default=0.0)
    service_group_id = db.Column(db.Integer, db.ForeignKey("service_groups.id"), nullable=True)
    assigned_employee_id = db.Column(db.Integer, db.ForeignKey("employees.id"), nullable=True)
    resolution_notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    assigned_employee = db.relationship("Employee", foreign_keys=[assigned_employee_id])


class IssueTrainingSample(db.Model):
    __tablename__ = "issue_training_samples"

    id = db.Column(db.Integer, primary_key=True)
    issue_id = db.Column(db.Integer, db.ForeignKey("issues.id"), nullable=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False)
    service_group_id = db.Column(db.Integer, db.ForeignKey("service_groups.id"), nullable=True)
    message = db.Column(db.Text, nullable=False)
    label = db.Column(db.String(120))
    channel = db.Column(db.String(32), default="web")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    company = db.relationship("Company")
    service_group = db.relationship("ServiceGroup")
    issue = db.relationship("Issue")

