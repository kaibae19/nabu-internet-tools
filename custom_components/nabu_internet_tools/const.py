"""Constants for nabu_internet_tools."""
from __future__ import annotations

DOMAIN = "nabu_internet_tools"

# Config entry data / option keys
CONF_SEARXNG_URL = "searxng_url"
CONF_ENABLED_TOOLS = "enabled_tools"
CONF_ANTHROPIC_API_KEY = "anthropic_api_key"
CONF_ANTHROPIC_MODEL = "anthropic_model"

# All tools the integration ships. Mirror the tool .name attribute.
TOOL_WEATHER = "get_weather_forecast"
TOOL_WEB_SEARCH = "web_search"
TOOL_WIKIPEDIA = "wikipedia_lookup"
TOOL_CONSULT = "consult_advanced_model"

ALL_TOOLS = (TOOL_WEATHER, TOOL_WEB_SEARCH, TOOL_WIKIPEDIA, TOOL_CONSULT)

# Sane default — keep weather + Wikipedia on; web search and consult are opt-in
# because they need extra setup (SearXNG URL / API key).
DEFAULT_ENABLED_TOOLS = (TOOL_WEATHER, TOOL_WIKIPEDIA)

# Cheapest/fastest Claude that's still genuinely smart for voice-length answers.
DEFAULT_ANTHROPIC_MODEL = "claude-haiku-4-5-20251001"
