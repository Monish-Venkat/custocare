from __future__ import annotations

import json
from typing import Any

import requests

from ..config import settings


class OllamaClientError(RuntimeError):
    pass


class OllamaClient:
    def __init__(self, base_url: str | None = None, model: str | None = None) -> None:
        self.base_url = base_url or settings.ollama_url
        self.model = model or settings.ollama_model

    def classify_issue(self, message: str, service_groups: list[str]) -> dict[str, Any]:
        prompt = self._build_prompt(message, service_groups)
        response = self._post(
            "/api/generate",
            {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
            },
        )

        try:
            data = json.loads(response.get("response", "{}"))
        except json.JSONDecodeError as exc:
            raise OllamaClientError("Unable to parse Ollama response") from exc

        label = data.get("label") or data.get("service_group")
        explanation = data.get("explanation", "")
        confidence = float(data.get("confidence", 0.7))

        return {
            "label": label,
            "explanation": explanation,
            "confidence": confidence,
            "raw": data,
        }

    def _build_prompt(self, message: str, service_groups: list[str]) -> str:
        return (
            "You are a smart support triage bot. "
            "Return strict JSON with keys label, explanation, confidence. "
            f"Allowed labels: {service_groups}. "
            f"Message: '''{message}'''."
        )

    def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        try:
            response = requests.post(url, json=payload, timeout=60)
            if response.status_code >= 300:
                error_msg = response.text
                # Try to extract a cleaner error message
                try:
                    error_data = response.json()
                    error_msg = error_data.get("error", error_msg)
                except:
                    pass
                raise OllamaClientError(f"Ollama error {response.status_code}: {error_msg}")
            return response.json()
        except requests.exceptions.ConnectionError as e:
            raise OllamaClientError(f"Cannot connect to Ollama at {self.base_url}. Is Ollama running?") from e
        except requests.exceptions.Timeout as e:
            raise OllamaClientError(f"Ollama request timed out after 60 seconds") from e
        except requests.exceptions.RequestException as e:
            raise OllamaClientError(f"Ollama request failed: {str(e)}") from e


ollama_client = OllamaClient()

