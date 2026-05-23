"""Nabu Internet Tools — register an LLM API of curated internet tools."""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import llm

from .api import InternetToolsAPI
from .const import DOMAIN


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up the integration from a config entry."""
    api = InternetToolsAPI(hass, entry)
    unregister = llm.async_register_api(hass, api)

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = unregister

    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unregister = hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
    if unregister:
        unregister()
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload when options change — picks up enabled-tools/SearXNG changes."""
    await hass.config_entries.async_reload(entry.entry_id)
