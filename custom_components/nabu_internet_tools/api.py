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
    CONF_ENABLED_TOOLS,
    CONF_SEARXNG_URL,
    DOMAIN,
    TOOL_WEATHER,
    TOOL_WEB_SEARCH,
    TOOL_WIKIPEDIA,
)
from .tools import WeatherForecastTool, WebSearchTool, WikipediaLookupTool


_API_PROMPT = (
    "You also have access to a set of internet tools for fetching information "
    "the Home Assistant entity state does not cover (weather forecasts, factual "
    "lookups, web search). Prefer querying Home Assistant entities first; reach "
    "for these tools when the user asks about the outside world, current events, "
    "or general knowledge."
)


class InternetToolsAPI(llm.API):
    """LLM API exposing curated internet tools."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(hass=hass, id=DOMAIN, name="Nabu Internet Tools")
        self._entry = entry

    async def async_get_api_instance(
        self, llm_context: llm.LLMContext
    ) -> llm.APIInstance:
        enabled = set(self._entry.options.get(CONF_ENABLED_TOOLS, []))
        searxng_url = self._entry.options.get(CONF_SEARXNG_URL) or self._entry.data.get(
            CONF_SEARXNG_URL, ""
        )

        tools: list[llm.Tool] = []
        if TOOL_WEATHER in enabled:
            tools.append(WeatherForecastTool())
        if TOOL_WIKIPEDIA in enabled:
            tools.append(WikipediaLookupTool())
        if TOOL_WEB_SEARCH in enabled and searxng_url:
            tools.append(WebSearchTool(searxng_url))

        return llm.APIInstance(
            api=self,
            api_prompt=_API_PROMPT,
            llm_context=llm_context,
            tools=tools,
        )
