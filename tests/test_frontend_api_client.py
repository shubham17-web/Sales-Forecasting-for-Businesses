from unittest.mock import Mock, patch

import requests

from frontend.api_client import APIClient, APIClientError


@patch("frontend.api_client.requests.get")
def test_api_client_get(mock_get):
    response = Mock()
    response.raise_for_status.return_value = None
    response.json.return_value = {"status": "ready"}
    mock_get.return_value = response

    client = APIClient("http://backend:8000")

    assert client.get("/ready") == {"status": "ready"}
    mock_get.assert_called_once_with(
        "http://backend:8000/ready",
        timeout=30.0,
    )


@patch(
    "frontend.api_client.requests.get",
    side_effect=requests.ConnectionError("offline"),
)
@patch("frontend.api_client.time.sleep")
def test_api_client_connection_error(_mock_sleep, _mock_get):
    client = APIClient("http://backend:8000")

    try:
        client.get("/ready")
    except APIClientError as exc:
        assert "Unable to connect" in str(exc)
    else:
        raise AssertionError("APIClientError was not raised")


@patch(
    "frontend.api_client.requests.get",
    side_effect=requests.Timeout("slow"),
)
@patch("frontend.api_client.time.sleep")
def test_api_client_timeout(_mock_sleep, _mock_get):
    client = APIClient("http://backend:8000", timeout=2.5)

    try:
        client.get("/ready")
    except APIClientError as exc:
        assert "timeout" in str(exc).lower()
    else:
        raise AssertionError("APIClientError was not raised")


@patch("frontend.api_client.time.sleep")
@patch(
    "frontend.api_client.requests.get",
    side_effect=[requests.Timeout("cold start"), requests.Timeout("cold start")],
)
def test_api_client_retries_transient_timeout(mock_get, _mock_sleep):
    response = Mock()
    response.raise_for_status.return_value = None
    response.json.return_value = {"status": "ready"}

    mock_get.side_effect = [
        requests.Timeout("cold start"),
        response,
    ]

    client = APIClient("http://backend:8000")

    assert client.get("/ready") == {"status": "ready"}
    assert mock_get.call_count == 2


@patch("frontend.api_client.requests.get")
def test_api_client_preserves_disabled_history_detail(mock_get):
    response = Mock()
    response.raise_for_status.side_effect = requests.HTTPError("503")
    response.json.return_value = {
        "detail": (
            "Forecast history is disabled in the public demo for security reasons."
        )
    }
    mock_get.return_value = response

    client = APIClient("http://backend:8000")

    try:
        client.get("/api/v1/forecast/runs")
    except APIClientError as exc:
        assert "disabled" in str(exc).lower()
        assert "security reasons" in str(exc).lower()
    else:
        raise AssertionError("APIClientError was not raised")
