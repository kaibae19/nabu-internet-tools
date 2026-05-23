"""consult_advanced_model — escalate a hard question to a more capable model.

Default backend is Anthropic Claude (Haiku 4.5). The local LLM hands a
question off when it doesn't trust its own answer; the remote model
returns a concise, voice-ready reply that the local LLM then relays.

Cost-aware by design: the system prompt forces brevity (1-2 sentences,
no markdown) and `max_tokens` is capped low. A typical voice escalation
runs a fraction of a cent on Haiku.
"""
from __future__ import annotations

import logging
from typing import Any

import httpx
import voluptuous as vol
from homeassistant.core import HomeAssistant
from homeassistant.helpers import llm

_LOG = logging.getLogger(__name__)

_API_URL = "https://api.anthropic.com/v1/messages"
_API_VERSION = "2023-06-01"
_MAX_TOKENS = 250
_TIMEOUT_S = 30.0

_SYSTEM_PROMPT = (
    "You are a concise assistant answering a question delegated from a smaller "
    "voice-assistant model. Reply in one or two short sentences suitable for "
    "spoken playback. Use natural prose only — no markdown, no lists, no URLs, "
    "no headings, no asterisks. If the question is broad, pick the single most "
    "useful angle and answer that — don't enumerate."
)


class ConsultAdvancedModelTool(llm.Tool):
    """Delegate hard questions to Claude (or any Anthropic Messages model)."""

    name = "consult_advanced_model"
    description = (
        "Delegate a question to a more capable model when the user asks "
        "something requiring nuanced reasoning, creative writing, code, "
        "complex math, or domain expertise where you're not confident in your "
        "own answer. Do NOT use this for: Home Assistant control (use the "
        "Assist tools), simple Q&A you can already answer, weather lookups "
        "(use get_weather_forecast), factual lookups already covered by "
        "wikipedia_lookup, or live information (use web_search if enabled). "
        "The returned 'answer' field is short and voice-ready — relay it to "
        "the user verbatim or with only minor polish."
    )
    parameters = vol.Schema(
        {
            vol.Required(
                "question",
                description="The user's original question, restated clearly.",
            ): str,
            vol.Optional(
                "context",
                description=(
                    "Any short context the advanced model needs — earlier "
                    "turns, the user's stated location, or other relevant "
                    "facts. Keep brief."
                ),
            ): str,
        }
    )

    def __init__(self, api_key: str, model: str) -> None:
        self._api_key = api_key
        self._model = model

    async def async_call(
        self,
        hass: HomeAssistant,
        tool_input: llm.ToolInput,
        llm_context: llm.LLMContext,
    ) -> dict[str, Any]:
        args = tool_input.tool_args
        question = args["question"].strip()
        context = args.get("context", "").strip()
        if not question:
            return {"error": "Empty question"}
        if not self._api_key:
            return {"error": "consult_advanced_model is not configured (no API key)."}

        user_msg = (
            f"Question: {question}\n\nContext: {context}" if context else question
        )

        _LOG.info("consult_advanced_model -> %s: %r", self._model, question[:120])

        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT_S) as client:
                r = await client.post(
                    _API_URL,
                    headers={
                        "x-api-key": self._api_key,
                        "anthropic-version": _API_VERSION,
                        "content-type": "application/json",
                    },
                    json={
                        "model": self._model,
                        "max_tokens": _MAX_TOKENS,
                        "system": _SYSTEM_PROMPT,
                        "messages": [{"role": "user", "content": user_msg}],
                    },
                )
        except httpx.HTTPError as e:
            _LOG.warning("anthropic request failed: %s", e)
            return {"error": f"Upstream request failed: {e}"}

        if r.status_code != 200:
            _LOG.warning("anthropic returned %d: %s", r.status_code, r.text[:500])
            return {
                "error": f"Upstream returned {r.status_code}",
                "detail": r.text[:300],
            }

        data = r.json()
        text = "".join(
            block.get("text", "")
            for block in data.get("content", [])
            if block.get("type") == "text"
        ).strip()
        if not text:
            return {"error": "Upstream returned no content"}

        return {
            "answer": text,
            "model": data.get("model", self._model),
        }
