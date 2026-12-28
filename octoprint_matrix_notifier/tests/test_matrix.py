import io
import json

import pytest

from octoprint_matrix_notifier.matrix import MatrixError, SimpleMatrixClient


@pytest.fixture
def client():
    return SimpleMatrixClient("https://matrix.example.org", access_token="test-token")


def mock_response(monkeypatch, payload):
    monkeypatch.setattr(
        "octoprint_matrix_notifier.matrix.urlopen",
        lambda request: io.BytesIO(json.dumps(payload).encode("utf-8")),
    )


def test_successful_response(client, monkeypatch):
    payload = {"user_id": "@alice:example.org"}
    mock_response(monkeypatch, payload)
    assert client.whoami() == payload


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        ({"errcode": "M_FORBIDDEN", "error": "Access denied"}, "M_FORBIDDEN: Access denied"),
        ({"errcode": "M_UNKNOWN"}, "M_UNKNOWN"),
    ],
)
def test_matrix_error_response(client, monkeypatch, payload, message):
    mock_response(monkeypatch, payload)
    with pytest.raises(MatrixError, match=message) as exc:
        client.whoami()
    assert exc.value.errcode == payload["errcode"]
