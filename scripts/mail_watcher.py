import os
import sys
import time

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
sys.path.insert(0, PROJECT_ROOT)

from backend.app import create_app  # noqa: E402
from backend.services.mail_ingestor import MailIngestor  # noqa: E402
from backend.services.classification_engine import classification_engine  # noqa: E402
from backend.database import db  # noqa: E402
from backend.models import Company, Issue, IssueTrainingSample, ServiceGroup  # noqa: E402


def process_company(company: Company):
    ingestor = MailIngestor()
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

    db.session.commit()


def main():
    app = create_app()
    with app.app_context():
        companies = Company.query.all()
        for company in companies:
            process_company(company)


if __name__ == "__main__":
    while True:
        main()
        time.sleep(60)

