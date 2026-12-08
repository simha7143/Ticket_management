from unittest.mock import patch

import pytest

from summarization import SummarizationServiceError


def test_summarize_without_real_api(client):
    with patch(
        "main.generate_summary",
        return_value="This is a mocked summary",
    ) as generate_summary_mock:
        response = client.post(
            "/summarize",
            json={"text": "Text that should be summarized."},
        )

    assert response.status_code == 200
    assert response.json() == {"summary": "This is a mocked summary"}
    generate_summary_mock.assert_called_once_with(
        "Text that should be summarized."
    )


@pytest.mark.parametrize("text", ["", "   "])
def test_summarize_rejects_empty_text(client, text):
    with patch("main.generate_summary") as generate_summary_mock:
        response = client.post("/summarize", json={"text": text})

    assert response.status_code == 422
    generate_summary_mock.assert_not_called()


def test_summarize_returns_gateway_error_when_service_fails(client):
    with patch(
        "main.generate_summary",
        side_effect=SummarizationServiceError("provider unavailable"),
    ) as generate_summary_mock:
        response = client.post(
            "/summarize",
            json={"text": "Text that should be summarized."},
        )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "The summarization provider failed to process the request"
    )
    assert "provider unavailable" not in response.text
    generate_summary_mock.assert_called_once_with(
        "Text that should be summarized."
    )
