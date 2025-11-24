import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass
class Settings:
    secret_key: str = os.getenv("SECRET_KEY", "dev-secret")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///../data/servicehub.db")
    jwt_secret_key: str = os.getenv("JWT_SECRET_KEY", "jwt-dev-secret")
    ollama_url: str = os.getenv("OLLAMA_URL", "http://localhost:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
    imap_host: str | None = os.getenv("IMAP_HOST")
    imap_email: str | None = os.getenv("IMAP_EMAIL")
    imap_password: str | None = os.getenv("IMAP_PASSWORD")
    smtp_host: str | None = os.getenv("SMTP_HOST")
    smtp_port: int = int(os.getenv("SMTP_PORT", 587))
    smtp_email: str | None = os.getenv("SMTP_EMAIL")
    smtp_password: str | None = os.getenv("SMTP_PASSWORD")
    notification_sender: str = os.getenv("CUSTOMER_NOTIFICATION_SENDER", "Support Bot")
    min_training_samples: int = int(os.getenv("MIN_TRAINING_SAMPLES", "200"))


settings = Settings()

