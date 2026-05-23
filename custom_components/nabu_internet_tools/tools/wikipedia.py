"""wikipedia_lookup — short factual summary from Wikipedia."""
from __future__ import annotations

from typing import Any
from urllib.parse import quote

import httpx
import voluptuous as vol
from homeassistant.core import HomeAssistant
from homeassistant.helpers import llm


class WikipediaLookupTool(llm.Tool):
    """Wikipedia summary of a topic."""

    name = "wikipedia_lookup"
    description = (
        "Look up a topic on Wikipedia and return a short factual summary. "
        "Useful for 'what is X', 'who is Y', 'tell me about Z'. Returns the "
        "summary text plus a URL for the full article. "
        "IMPORTANT: When responding to the user, quote the 'summary' field "
        "verbatim or paraphrase only the facts it contains — do not invent "
        "additional details about the subject."
    )
    parameters = vol.Schema(
        {
            vol.Required(
                "topic",
                description="The thing to look up — a person, place, concept, event, etc.",
            ): str,
        }
    )

    async def async_call(
        self,
        hass: HomeAssistant,
        tool_input: llm.ToolInput,
        llm_context: llm.LLMContext,
    ) -> dict[str, Any]:
        topic = tool_input.tool_args["topic"].strip()
        if not topic:
            return {"error": "Empty topic"}

        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote(topic)}"
            r = await client.get(url, headers={"User-Agent": "nabu-internet-tools/0.1"})

            if r.status_code == 404:
                # Fall back to a search to suggest the closest match
                s = await client.get(
                    "https://en.wikipedia.org/w/api.php",
                    params={
                        "action": "opensearch",
                        "search": topic,
                        "limit": 3,
                        "format": "json",
                    },
                )
                s.raise_for_status()
                suggestions = s.json()[1] if isinstance(s.json(), list) and len(s.json()) > 1 else []
                return {
                    "error": f"No Wikipedia article for '{topic}'",
                    "suggestions": suggestions,
                }

            r.raise_for_status()
            data = r.json()

        return {
            "title": data.get("title"),
            "summary": data.get("extract"),
            "url": data.get("content_urls", {}).get("desktop", {}).get("page"),
        }
