import os
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
sys.path.insert(0, PROJECT_ROOT)

from backend.app import create_app  # noqa: E402
from backend.services.classification_engine import classification_engine  # noqa: E402
from backend.models import Company  # noqa: E402


def main():
    app = create_app()
    with app.app_context():
        for company in Company.query.all():
            classification_engine.maybe_train_model(company.id)
        print("Training complete.")


if __name__ == "__main__":
    main()

