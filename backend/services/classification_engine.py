from __future__ import annotations

import pathlib
from dataclasses import dataclass
from typing import Any

import joblib
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC

from ..config import settings
from ..database import db
from ..models import IssueTrainingSample, ServiceGroup
from .ollama_client import ollama_client, OllamaClientError

MODEL_PATH = pathlib.Path(__file__).resolve().parents[1] / "models" / "issue_classifier.joblib"


def ensure_model_dir() -> None:
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)


@dataclass
class ClassificationResult:
    label: str | None
    confidence: float
    source: str
    explanation: str


class ClassificationEngine:
    def __init__(self) -> None:
        ensure_model_dir()
        self._model: Pipeline | None = None

    def classify(self, message: str, company_id: int) -> ClassificationResult:
        if self._has_local_model():
            result = self._predict_with_model(message)
            if result:
                return result

        try:
            return self._predict_with_ollama(message, company_id)
        except OllamaClientError:
            # Fallback to keyword-based classification when Ollama fails
            return self._predict_with_keywords(message, company_id)

    def maybe_train_model(self, company_id: int) -> None:
        samples = (
            IssueTrainingSample.query.filter_by(company_id=company_id)
            .filter(IssueTrainingSample.service_group_id.isnot(None))
            .all()
        )
        if len(samples) < settings.min_training_samples:
            return

        df = pd.DataFrame(
            [{"text": sample.message, "label": sample.service_group_id} for sample in samples]
        )
        if df.empty:
            return

        pipeline = Pipeline([("tfidf", TfidfVectorizer()), ("clf", LinearSVC())])
        pipeline.fit(df["text"], df["label"])
        joblib.dump(pipeline, MODEL_PATH)
        self._model = pipeline

    def _predict_with_model(self, message: str) -> ClassificationResult | None:
        model = self._load_model()
        if not model:
            return None
        label = model.predict([message])[0]
        return ClassificationResult(
            label=str(label),
            confidence=0.85,
            source="ml-model",
            explanation="Predicted via fine-tuned classical ML model.",
        )

    def _predict_with_ollama(self, message: str, company_id: int) -> ClassificationResult:
        groups = ServiceGroup.query.filter_by(company_id=company_id).all()
        group_names = [group.name for group in groups]
        response = ollama_client.classify_issue(message, group_names)
        label = response.get("label")
        return ClassificationResult(
            label=label,
            confidence=float(response.get("confidence", 0.7)),
            source="ollama",
            explanation=response.get("explanation", ""),
        )

    def _predict_with_keywords(self, message: str, company_id: int) -> ClassificationResult:
        """Fallback keyword-based classifier when Ollama is unavailable."""
        groups = ServiceGroup.query.filter_by(company_id=company_id).all()
        if not groups:
            return ClassificationResult(
                label=None,
                confidence=0.0,
                source="fallback",
                explanation="No service groups available for classification.",
            )

        message_lower = message.lower()
        best_match = None
        best_score = 0

        for group in groups:
            # Simple keyword matching: check if group name (or parts of it) appear in message
            group_name_lower = group.name.lower()
            group_words = group_name_lower.split()
            
            score = 0
            # Exact match gets highest score
            if group_name_lower in message_lower:
                score = 10
            # Partial word matches
            else:
                for word in group_words:
                    if len(word) > 3 and word in message_lower:
                        score += 2

            if score > best_score:
                best_score = score
                best_match = group.name

        if best_match and best_score > 0:
            return ClassificationResult(
                label=best_match,
                confidence=min(0.6, best_score / 10.0),  # Lower confidence for keyword matching
                source="fallback-keywords",
                explanation=f"Classified using keyword matching (Ollama unavailable). Matched '{best_match}'.",
            )

        # If no match found, return first group with very low confidence
        return ClassificationResult(
            label=groups[0].name,
            confidence=0.3,
            source="fallback-default",
            explanation="Ollama unavailable. Assigned to first service group with low confidence. Please review manually.",
        )

    def _has_local_model(self) -> bool:
        return MODEL_PATH.exists()

    def _load_model(self) -> Pipeline | None:
        if self._model:
            return self._model
        if not self._has_local_model():
            return None
        self._model = joblib.load(MODEL_PATH)
        return self._model


classification_engine = ClassificationEngine()

