import json
from typing import Any, Dict

import openai
from openai import OpenAI

from ..config import OPENAI_API_KEY, OPENAI_MODEL
from ..models import AnalysisResult
from ..utils.retry import retry


def _is_retryable_openai_error(exc: Exception) -> bool:
    retryable_classes = []
    for name in ("RateLimitError", "APITimeoutError", "APIConnectionError", "InternalServerError"):
        cls = getattr(openai, name, None)
        if cls is not None:
            retryable_classes.append(cls)
    if retryable_classes and isinstance(exc, tuple(retryable_classes)):
        return True
    status = getattr(exc, "status_code", None) or getattr(getattr(exc, "response", None), "status_code", None)
    if status in {429, 500, 502, 503, 504}:
        return True
    return False


def analyze_extraction(extraction: Dict[str, Any]) -> AnalysisResult:
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is not set")

    client = OpenAI(api_key=OPENAI_API_KEY)
    instructions = (
        "You are an Amazon marketplace strategist. "
        "Return ONLY valid JSON that matches the requested schema. "
        "No markdown, no commentary."
    )
    user_payload = {
        "task": "Analyze brand presence and produce strategic insights.",
        "schema": {
            "competitive_positioning": "string",
            "opportunities": ["string"],
            "recommendations": ["string"],
            "category_trends": "string",
            "comparison_table": [
                {
                    "product": "string",
                    "price": "string",
                    "rating": "string",
                    "reviews": "string",
                    "notes": "string",
                }
            ],
        },
        "extraction": extraction,
    }

    def _call_openai() -> Any:
        return client.responses.parse(
            model=OPENAI_MODEL,
            instructions=instructions,
            input=json.dumps(user_payload),
            reasoning={"effort": "medium"},
            text={"verbosity": "low"},
            text_format=AnalysisResult,
        )

    response = retry(
        _call_openai,
        retries=3,
        backoff_seconds=0.5,
        retry_on=_is_retryable_openai_error,
    )

    parsed = getattr(response, "output_parsed", None)
    if not parsed:
        raise RuntimeError("OpenAI response did not return parsed output")
    if isinstance(parsed, AnalysisResult):
        return parsed
    return AnalysisResult(**parsed)
