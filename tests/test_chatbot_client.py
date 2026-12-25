import httpx
import pytest

from app.core.exceptions import ServiqUnavailableException
from app.modules.chatbot.client import ServiqClient


@pytest.mark.parametrize("failure", [
    httpx.ReadTimeout("upstream timed out"),
    httpx.ConnectError("connection refused"),
])
def test_serviq_transport_errors_are_mapped(monkeypatch, failure) -> None:
    class FakeHttpClient:
        def __init__(self, timeout):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, *args, **kwargs):
            raise failure

    monkeypatch.setattr("app.modules.chatbot.client.httpx.Client", FakeHttpClient)
    client = ServiqClient(base_url="https://serviq.example/chat", api_key="test-secret")

    with pytest.raises(ServiqUnavailableException) as error:
        client.send_message({"message": "hello"})

    assert error.value.status_code == 502
    assert "test-secret" not in str(error.value)
    assert "upstream timed out" not in str(error.value)


def test_serviq_http_error_is_mapped_without_logging_body(monkeypatch, caplog) -> None:
    response = httpx.Response(
        503,
        request=httpx.Request("POST", "https://serviq.example/chat"),
        text="private-upstream-secret",
    )

    class FakeHttpClient:
        def __init__(self, timeout):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, *args, **kwargs):
            return response

    monkeypatch.setattr("app.modules.chatbot.client.httpx.Client", FakeHttpClient)
    client = ServiqClient(base_url="https://serviq.example/chat", api_key="test-secret")

    with pytest.raises(ServiqUnavailableException) as error:
        client.send_message({"message": "hello"})

    assert error.value.status_code == 502
    assert "503" in str(error.value)
    assert "private-upstream-secret" not in caplog.text
    assert "test-secret" not in caplog.text
