"""Constants for nabu_internet_tools."""
from __future__ import annotations

DOMAIN = "nabu_internet_tools"

# Config entry data / option keys
CONF_SEARXNG_URL = "searxng_url"
CONF_ENABLED_TOOLS = "enabled_tools"

# All tools the integration ships. Mirror the tool .name attribute.
TOOL_WEATHER = "get_weather_forecast"
TOOL_WEB_SEARCH = "web_search"
TOOL_WIKIPEDIA = "wikipedia_lookup"

ALL_TOOLS = (TOOL_WEATHER, TOOL_WEB_SEARCH, TOOL_WIKIPEDIA)

# Sane default — user keeps Wikipedia + weather, opts into web search.
DEFAULT_ENABLED_TOOLS = (TOOL_WEATHER, TOOL_WIKIPEDIA)
