from typing import Any

import httpx

from app.core.config import settings
from app.core.exceptions import ServiqUnavailableException
from app.core.logging import get_logger

logger = get_logger(__name__)


class ServiqClient:
    def __init__(
        self,
        base_url: str | None = None,
        api_key: str | None = None,
        timeout_seconds: float | None = None,
        model_name: str = "serviq",
    ) -> None:
        self.base_url = (base_url or settings.SERVIQ_API_URL).rstrip("/")
        self.api_key = api_key if api_key is not None else settings.SERVIQ_API_KEY
        self.timeout_seconds = (
            timeout_seconds if timeout_seconds is not None else settings.SERVIQ_TIMEOUT_SECONDS
        )
        self.model_name = model_name

    def _build_headers(self) -> dict[str, str]:
        headers: dict[str, str] = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
            headers["X-API-Key"] = self.api_key
        return headers

    def _is_chat_completions(self) -> bool:
        return self.base_url.endswith("/v1/chat/completions")

    def _build_request_payload(self, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._is_chat_completions():
            return payload

        messages: list[dict[str, str]] = []
        context = payload.get("context")
        if isinstance(context, dict) and context:
            messages.append({"role": "system", "content": f"Context: {context}"})

        user_message = str(payload.get("message") or "")
        messages.append({"role": "user", "content": user_message})

        return {
            "model": payload.get("model") or self.model_name,
            "messages": messages,
        }

    def _normalize_response(self, data: Any, payload: dict[str, Any]) -> dict[str, Any]:
        session_id = payload.get("session_id")
        if isinstance(data, dict) and isinstance(data.get("choices"), list) and data["choices"]:
            first = data["choices"][0] or {}
            msg = first.get("message") if isinstance(first, dict) else {}
            content = msg.get("content") if isinstance(msg, dict) else ""
            return {
                "reply": content or "",
                "session_id": session_id,
                "provider": "serviq",
                "metadata": {"usage": data.get("usage"), "model": data.get("model")},
            }
        if not isinstance(data, dict):
            return {"reply": str(data), "session_id": session_id}
        return data

    def send_message(self, payload: dict[str, Any]) -> dict[str, Any]:
        if not self.base_url:
            raise ServiqUnavailableException("URL de l'API Serviq non configuree")

        request_payload = self._build_request_payload(payload)

        try:
            with httpx.Client(timeout=self.timeout_seconds) as client:
                response = client.post(
                    self.base_url,
                    json=request_payload,
                    headers=self._build_headers(),
                )
                response.raise_for_status()
        except httpx.TimeoutException as exc:
            logger.warning("Timeout lors de l'appel a Serviq (%s)", self.base_url)
            raise ServiqUnavailableException(
                "Le service chatbot Serviq a expire (timeout)"
            ) from exc
        except httpx.RequestError as exc:
            logger.error("Erreur reseau vers Serviq (%s) : %s", self.base_url, exc)
            raise ServiqUnavailableException(
                "Impossible de joindre le service chatbot Serviq"
            ) from exc
        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code
            logger.error(
                "Erreur HTTP retournee par Serviq : status=%s body=%s",
                status_code,
                exc.response.text[:300],
            )
            raise ServiqUnavailableException(
                f"Le service chatbot Serviq a retourne une erreur ({status_code})"
            ) from exc

        try:
            data = response.json()
        except ValueError as exc:
            logger.error("Reponse JSON invalide de la part de Serviq")
            raise ServiqUnavailableException(
                "Reponse invalide recue du service chatbot Serviq"
            ) from exc

        return self._normalize_response(data, payload)