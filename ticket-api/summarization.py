import os

import httpx


OPENAI_CHAT_COMPLETIONS_URL = "https://api.openai.com/v1/chat/completions"


class SummarizationConfigurationError(RuntimeError):
    pass


class SummarizationServiceError(RuntimeError):
    pass


def generate_summary(text: str) -> str:
    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        raise SummarizationConfigurationError(
            "Summarization is not configured. Set the LLM_API_KEY environment variable."
        )

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
    if not model:
        raise SummarizationConfigurationError(
            "Summarization is not configured. Set OPENAI_MODEL to a model name."
        )

    try:
        response = httpx.post(
            OPENAI_CHAT_COMPLETIONS_URL,
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": model,
                "messages": [
                    {
                        "role": "system",
                        "content": "Summarize the user's text concisely.",
                    },
                    {"role": "user", "content": text},
                ],
            },
            timeout=30.0,
        )
        response.raise_for_status()
        summary = response.json()["choices"][0]["message"]["content"]
    except httpx.HTTPError:
        raise SummarizationServiceError(
            "The summarization provider request failed"
        ) from None
    except (ValueError, KeyError, IndexError, TypeError):
        raise SummarizationServiceError(
            "The summarization provider returned an invalid response"
        ) from None

    if not isinstance(summary, str) or not summary.strip():
        raise SummarizationServiceError(
            "The summarization provider returned an empty summary"
        )

    return summary.strip()
