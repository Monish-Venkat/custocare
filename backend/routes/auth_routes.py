from __future__ import annotations

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from sqlalchemy import func

from ..database import db
from ..models import Company, Employee, ServiceGroup


auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register-owner")
def register_owner():
    payload = request.get_json() or {}
    company_name = payload.get("companyName")
    owner_name = payload.get("ownerName")
    email = payload.get("email")
    password = payload.get("password")
    groups = payload.get("serviceGroups", [])

    if not all([company_name, owner_name, email, password]):
        return jsonify({"message": "Missing fields"}), 400

    company = Company(name=company_name, owner_email=email)
    owner = Employee(name=owner_name, email=email, role="owner", company=company)
    owner.set_password(password)
    company.owner_password_hash = owner.password_hash

    db.session.add(company)
    db.session.add(owner)

    for group in groups:
        service_group = ServiceGroup(
            name=group.get("name"),
            description=group.get("description"),
            company=company,
        )
        db.session.add(service_group)

    db.session.commit()

    return jsonify({"companyCode": company.code}), 201


@auth_bp.post("/register-employee")
def register_employee():
    payload = request.get_json() or {}
    company_code = payload.get("companyCode")
    service_group_id = payload.get("serviceGroupId")
    name = payload.get("name")
    email = payload.get("email")
    password = payload.get("password")

    # Case-insensitive lookup for company code
    company = Company.query.filter(func.lower(Company.code) == company_code.lower()).first()
    if not company:
        return jsonify({"message": "Invalid company code"}), 404

    group = ServiceGroup.query.filter_by(id=service_group_id, company_id=company.id).first()
    if not group:
        return jsonify({"message": "Invalid service group"}), 404

    employee = Employee(
        name=name,
        email=email,
        role="agent",
        company=company,
        service_group=group,
    )
    employee.set_password(password)
    db.session.add(employee)
    db.session.commit()

    return jsonify({"message": "Employee registered"}), 201


@auth_bp.post("/login")
def login():
    payload = request.get_json() or {}
    email = payload.get("email")
    password = payload.get("password")

    employee = Employee.query.filter_by(email=email).first()
    if not employee or not employee.check_password(password):
        return jsonify({"message": "Invalid credentials"}), 401

    token = create_access_token(identity=str(employee.id), additional_claims={"role": employee.role})
    return (
        jsonify(
            {
                "accessToken": token,
                "role": employee.role,
                "companyId": employee.company_id,
                "serviceGroupId": employee.service_group_id,
                "employeeId": employee.id,
            }
        ),
        200,
    )


@auth_bp.get("/me")
@jwt_required()
def me():
    employee_id = get_jwt_identity()
    employee = Employee.query.get(employee_id)
    if not employee:
        return jsonify({"message": "Not found"}), 404
    return jsonify(
        {
            "name": employee.name,
            "email": employee.email,
            "role": employee.role,
            "companyId": employee.company_id,
            "serviceGroupId": employee.service_group_id,
        }
    )

