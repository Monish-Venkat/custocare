from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func

from ..models import Company, Employee


company_bp = Blueprint("company", __name__, url_prefix="/api/company")


@company_bp.get("/service-groups")
@jwt_required()
def service_groups():
    employee_id = get_jwt_identity()
    employee = Employee.query.get(employee_id)
    company = Company.query.get(employee.company_id)
    return jsonify(
        [
            {"id": group.id, "name": group.name, "description": group.description}
            for group in company.service_groups
        ]
    )


@company_bp.get("/public/<company_code>/service-groups")
def public_service_groups(company_code: str):
    # Case-insensitive lookup for company code
    company = Company.query.filter(func.lower(Company.code) == company_code.lower()).first_or_404()
    return jsonify(
        [
            {"id": group.id, "name": group.name, "description": group.description}
            for group in company.service_groups
        ]
    )

