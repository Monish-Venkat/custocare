from __future__ import annotations

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func

from ..database import db
from ..models import Company, Employee, Issue, IssueTrainingSample, ServiceGroup
from ..services.classification_engine import classification_engine
from ..services.notifier import notification_service


issues_bp = Blueprint("issues", __name__, url_prefix="/api/issues")


@issues_bp.post("/classify")
def classify_issue():
    payload = request.get_json() or {}
    company_code = payload.get("companyCode")
    customer_name = payload.get("customerName")
    customer_contact = payload.get("customerContact")
    channel = payload.get("channel", "web")
    message = payload.get("message")

    if not message or not company_code:
        return jsonify({"message": "companyCode and message are required"}), 400

    # Case-insensitive lookup for company code
    company = Company.query.filter(func.lower(Company.code) == company_code.lower()).first()
    if not company:
        return jsonify({"message": "Company not found"}), 404

    result = classification_engine.classify(message, company.id)
    label = result.label
    service_group = None
    if label:
        service_group = ServiceGroup.query.filter_by(name=label, company_id=company.id).first()

    issue = Issue(
        customer_name=customer_name,
        customer_contact=customer_contact,
        channel=channel,
        message=message,
        classification_source=result.source,
        confidence=result.confidence,
        service_group=service_group,
    )
    db.session.add(issue)

    training_sample = IssueTrainingSample(
        issue=issue,
        company=company,
        service_group=service_group,
        message=message,
        label=service_group.name if service_group else None,
        channel=channel,
    )
    db.session.add(training_sample)

    db.session.commit()
    classification_engine.maybe_train_model(company.id)

    return (
        jsonify(
            {
                "issueId": issue.id,
                "serviceGroup": service_group.name if service_group else None,
                "confidence": result.confidence,
                "source": result.source,
                "explanation": result.explanation,
            }
        ),
        201,
    )


@issues_bp.get("")
@jwt_required()
def list_issues():
    employee_id = get_jwt_identity()
    employee = Employee.query.get(employee_id)
    query = Issue.query
    if employee.role != "owner":
        query = query.filter_by(service_group_id=employee.service_group_id)
    issues = query.order_by(Issue.created_at.desc()).limit(100).all()
    return jsonify(
        [
            {
                "id": issue.id,
                "message": issue.message,
                "status": issue.status,
                "serviceGroup": issue.service_group.name if issue.service_group else None,
                "confidence": issue.confidence,
                "channel": issue.channel,
                "createdAt": issue.created_at.isoformat(),
            }
            for issue in issues
        ]
    )


@issues_bp.post("/<int:issue_id>/resolve")
@jwt_required()
def resolve_issue(issue_id: int):
    payload = request.get_json() or {}
    resolution_notes = payload.get("resolutionNotes", "")

    issue = Issue.query.get_or_404(issue_id)
    issue.status = "resolved"
    issue.resolution_notes = resolution_notes

    db.session.commit()

    message = (
        f"Hi {issue.customer_name or 'there'}, your issue has been resolved. "
        f"Notes: {resolution_notes}"
    )
    if issue.customer_contact:
        notification_service.send_resolution_email(issue.customer_contact, message)

    return jsonify({"message": "Issue resolved"}), 200


@issues_bp.get("/training-samples")
@jwt_required()
def training_samples():
    employee_id = get_jwt_identity()
    employee = Employee.query.get(employee_id)
    samples = (
        IssueTrainingSample.query.filter_by(company_id=employee.company_id)
        .order_by(IssueTrainingSample.created_at.desc())
        .limit(200)
        .all()
    )
    return jsonify(
        [
            {
                "id": sample.id,
                "message": sample.message,
                "label": sample.label,
                "channel": sample.channel,
                "createdAt": sample.created_at.isoformat(),
            }
            for sample in samples
        ]
    )

