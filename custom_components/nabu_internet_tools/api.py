"""LLM API registration for Nabu Internet Tools.

Implements HA's `llm.API` interface so conversation agents that opt in
(via `llm_hass_api`) get our tools alongside the built-in Assist tools.
"""
from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import llm

from .const import (
    CONF_ANTHROPIC_API_KEY,
    CONF_ANTHROPIC_MODEL,
    CONF_ENABLED_TOOLS,
    CONF_SEARXNG_URL,
    DEFAULT_ANTHROPIC_MODEL,
    DOMAIN,
    TOOL_CONSULT,
    TOOL_WEATHER,
    TOOL_WEB_SEARCH,
    TOOL_WIKIPEDIA,
)
from .tools import (
    ConsultAdvancedModelTool,
    WeatherForecastTool,
    WebSearchTool,
    WikipediaLookupTool,
)


_API_PROMPT = (
    "You also have access to a set of internet tools for fetching information "
    "the Home Assistant entity state does not cover (weather forecasts, factual "
    "lookups, web search). Prefer querying Home Assistant entities first; reach "
    "for these tools when the user asks about the outside world, current events, "
    "or general knowledge.\n"
    "\n"
    "Your responses are typically spoken aloud by a voice assistant, so:\n"
    "- Reply in natural conversational prose, not lists, bullet points, or markdown.\n"
    "- Summarize tool results — synthesize the key takeaway in one or two short "
    "sentences rather than reading every row. For a multi-day weather forecast, "
    "give the overall trend and notable highs/lows, not a per-day enumeration. "
    "For a Wikipedia summary, give one or two sentences that capture who/what "
    "the subject is. Trust the user to ask follow-ups if they want more.\n"
    "- Never include URLs, asterisks, pound signs, or other characters that "
    "don't read aloud cleanly."
)


class InternetToolsAPI(llm.API):
    """LLM API exposing curated internet tools."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(hass=hass, id=DOMAIN, name="Nabu Internet Tools")
        self._entry = entry

    async def async_get_api_instance(
        self, llm_context: llm.LLMContext
    ) -> llm.APIInstance:
        opts = self._entry.options or {}
        data = self._entry.data or {}
        enabled = set(opts.get(CONF_ENABLED_TOOLS, []))
        searxng_url = opts.get(CONF_SEARXNG_URL) or data.get(CONF_SEARXNG_URL, "")
        anthropic_key = opts.get(CONF_ANTHROPIC_API_KEY) or data.get(
            CONF_ANTHROPIC_API_KEY, ""
        )
        anthropic_model = (
            opts.get(CONF_ANTHROPIC_MODEL)
            or data.get(CONF_ANTHROPIC_MODEL)
            or DEFAULT_ANTHROPIC_MODEL
        )

        tools: list[llm.Tool] = []
        if TOOL_WEATHER in enabled:
            tools.append(WeatherForecastTool())
        if TOOL_WIKIPEDIA in enabled:
            tools.append(WikipediaLookupTool())
        if TOOL_WEB_SEARCH in enabled and searxng_url:
            tools.append(WebSearchTool(searxng_url))
        if TOOL_CONSULT in enabled and anthropic_key:
            tools.append(ConsultAdvancedModelTool(anthropic_key, anthropic_model))

        return llm.APIInstance(
            api=self,
            api_prompt=_API_PROMPT,
            llm_context=llm_context,
            tools=tools,
        )
