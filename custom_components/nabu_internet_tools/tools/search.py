"""web_search — query a SearXNG instance and return result snippets.

Defaults to the user-configured SearXNG. Keeps queries local-first: the
intent here is to use the user's own meta-search instance (which the user
already runs alongside this kind of stack), not to ship a default
third-party search backend.
"""
from __future__ import annotations

from typing import Any

import httpx
import voluptuous as vol
from homeassistant.core import HomeAssistant
from homeassistant.helpers import llm

from ..const import CONF_SEARXNG_URL


class WebSearchTool(llm.Tool):
    """Local-first web search via SearXNG."""

    name = "web_search"
    description = (
        "Search the web and return the top result snippets. Use when the user "
        "asks about something the other tools don't cover (current events, "
        "recommendations, troubleshooting, anything live). Returns a list of "
        "{title, url, snippet}."
    )
    parameters = vol.Schema(
        {
            vol.Required("query", description="The search query."): str,
            vol.Optional(
                "num_results",
                description="How many results to return (1-10).",
                default=5,
            ): vol.All(vol.Coerce(int), vol.Range(min=1, max=10)),
        }
    )

    def __init__(self, searxng_url: str) -> None:
        self._searxng_url = searxng_url.rstrip("/")

    async def async_call(
        self,
        hass: HomeAssistant,
        tool_input: llm.ToolInput,
        llm_context: llm.LLMContext,
    ) -> dict[str, Any]:
        query = tool_input.tool_args["query"].strip()
        num = int(tool_input.tool_args.get("num_results", 5))
        if not query:
            return {"error": "Empty query"}
        if not self._searxng_url:
            return {"error": "Web search not configured (no SearXNG URL set)."}

        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            r = await client.get(
                f"{self._searxng_url}/search",
                params={"q": query, "format": "json"},
                headers={"User-Agent": "nabu-internet-tools/0.1"},
            )
            r.raise_for_status()
            data = r.json()

        results = []
        for item in (data.get("results") or [])[:num]:
            results.append(
                {
                    "title": item.get("title"),
                    "url": item.get("url"),
                    "snippet": item.get("content"),
                }
            )
        return {"query": query, "results": results}
