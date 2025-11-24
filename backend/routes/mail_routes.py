from flask import Blueprint, jsonify

from ..services.mail_ingestor import MailIngestor
from ..services.classification_engine import classification_engine
from ..database import db
from ..models import Company, Issue, IssueTrainingSample, ServiceGroup


mail_bp = Blueprint("mail", __name__, url_prefix="/api/mail")


@mail_bp.post("/ingest/<company_code>")
def ingest(company_code: str):
    company = Company.query.filter_by(code=company_code).first_or_404()
    ingestor = MailIngestor()
    processed = []
    for message in ingestor.fetch_unread():
        result = classification_engine.classify(message.body, company.id)
        group = None
        if result.label:
            group = ServiceGroup.query.filter_by(name=result.label, company_id=company.id).first()

        issue = Issue(
            customer_name=message.sender,
            customer_contact=message.sender,
            channel="email",
            message=message.body,
            classification_source=result.source,
            confidence=result.confidence,
            service_group=group,
        )
        db.session.add(issue)
        sample = IssueTrainingSample(
            issue=issue,
            company=company,
            service_group=group,
            message=message.body,
            label=group.name if group else None,
            channel="email",
        )
        db.session.add(sample)
        processed.append({"subject": message.subject, "sender": message.sender})

    db.session.commit()
    return jsonify({"processed": processed})

