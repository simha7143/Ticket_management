from unittest.mock import Mock

import httpx
import pytest

import main
import summarization
from summarization import (
    SummarizationConfigurationError,
    SummarizationServiceError,
    generate_summary,
)


def test_summarize_returns_summary_from_mocked_service(client, monkeypatch):
    generate_summary_mock = Mock(return_value="A concise summary.")
    monkeypatch.setattr(main, "generate_summary", generate_summary_mock)

    response = client.post(
        "/summarize",
        json={"text": "A longer piece of text to summarize."},
    )

    assert response.status_code == 200
    assert response.json() == {"summary": "A concise summary."}
    generate_summary_mock.assert_called_once_with(
        "A longer piece of text to summarize."
    )


@pytest.mark.parametrize("text", ["", "   "])
def test_summarize_rejects_empty_or_whitespace_text(client, text):
    response = client.post("/summarize", json={"text": text})

    assert response.status_code == 422


def test_summarize_maps_provider_failure_to_gateway_error(client, monkeypatch):
    def fail_summary(_text):
        raise SummarizationServiceError("provider details must not be exposed")

    monkeypatch.setattr(main, "generate_summary", fail_summary)

    response = client.post("/summarize", json={"text": "Summarize this."})

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "The summarization provider failed to process the request"
    )
    assert "provider details must not be exposed" not in response.text


def test_summarize_reports_missing_configuration_without_calling_provider(
    client, monkeypatch
):
    monkeypatch.delenv("LLM_API_KEY", raising=False)

    response = client.post("/summarize", json={"text": "Text to summarize."})

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Summarization is not configured. "
        "Set the LLM_API_KEY environment variable."
    )


def test_generate_summary_rejects_missing_api_key(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    post_mock = Mock()
    monkeypatch.setattr(summarization.httpx, "post", post_mock)

    with pytest.raises(SummarizationConfigurationError, match="LLM_API_KEY"):
        generate_summary("Text to summarize.")

    post_mock.assert_not_called()


def test_generate_summary_rejects_blank_model(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key-not-a-credential")
    monkeypatch.setenv("OPENAI_MODEL", "  ")
    post_mock = Mock()
    monkeypatch.setattr(summarization.httpx, "post", post_mock)

    with pytest.raises(SummarizationConfigurationError, match="OPENAI_MODEL"):
        generate_summary("Text to summarize.")

    post_mock.assert_not_called()


def test_generate_summary_uses_default_model_and_trims_provider_output(
    monkeypatch,
):
    monkeypatch.setenv("LLM_API_KEY", "test-key-not-a-credential")
    monkeypatch.delenv("OPENAI_MODEL", raising=False)
    response = Mock()
    response.json.return_value = {
        "choices": [{"message": {"content": "  A concise summary. \n"}}]
    }
    post_mock = Mock(return_value=response)
    monkeypatch.setattr(summarization.httpx, "post", post_mock)

    result = generate_summary("Long input text.")

    assert result == "A concise summary."
    post_mock.assert_called_once_with(
        summarization.OPENAI_CHAT_COMPLETIONS_URL,
        headers={"Authorization": "Bearer test-key-not-a-credential"},
        json={
            "model": "gpt-4o-mini",
            "messages": [
                {
                    "role": "system",
                    "content": "Summarize the user's text concisely.",
                },
                {"role": "user", "content": "Long input text."},
            ],
        },
        timeout=30.0,
    )
    response.raise_for_status.assert_called_once_with()


def test_generate_summary_maps_provider_http_errors(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key-not-a-credential")
    monkeypatch.delenv("OPENAI_MODEL", raising=False)
    monkeypatch.setattr(
        summarization.httpx,
        "post",
        Mock(side_effect=httpx.ConnectError("provider detail")),
    )

    with pytest.raises(
        SummarizationServiceError,
        match="The summarization provider request failed",
    ) as error:
        generate_summary("Text to summarize.")

    assert "provider detail" not in str(error.value)


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        ({}, "invalid response"),
        ({"choices": []}, "invalid response"),
        ({"choices": [{}]}, "invalid response"),
        ({"choices": [{"message": {"content": None}}]}, "empty summary"),
        ({"choices": [{"message": {"content": "   "}}]}, "empty summary"),
    ],
)
def test_generate_summary_rejects_invalid_provider_payloads(
    monkeypatch, payload, message
):
    monkeypatch.setenv("LLM_API_KEY", "test-key-not-a-credential")
    monkeypatch.delenv("OPENAI_MODEL", raising=False)
    response = Mock()
    response.json.return_value = payload
    monkeypatch.setattr(summarization.httpx, "post", Mock(return_value=response))

    with pytest.raises(SummarizationServiceError, match=message):
        generate_summary("Text to summarize.")


def test_generate_summary_maps_json_decode_errors(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key-not-a-credential")
    monkeypatch.delenv("OPENAI_MODEL", raising=False)
    response = Mock()
    response.json.side_effect = ValueError("invalid JSON details")
    monkeypatch.setattr(summarization.httpx, "post", Mock(return_value=response))

    with pytest.raises(
        SummarizationServiceError,
        match="The summarization provider returned an invalid response",
    ):
        generate_summary("Text to summarize.")
