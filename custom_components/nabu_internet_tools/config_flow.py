"""Config + options flow for Nabu Internet Tools."""
from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)

from .const import (
    ALL_TOOLS,
    CONF_ENABLED_TOOLS,
    CONF_SEARXNG_URL,
    DEFAULT_ENABLED_TOOLS,
    DOMAIN,
)


def _tool_select() -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=[SelectOptionDict(value=t, label=t) for t in ALL_TOOLS],
            multiple=True,
            mode=SelectSelectorMode.LIST,
        )
    )


class NabuInternetToolsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """First-time setup: one global config entry."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.FlowResult:
        # Only one config entry — this integration's tools are global, not per-device.
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")

        if user_input is not None:
            return self.async_create_entry(
                title="Nabu Internet Tools",
                data={CONF_SEARXNG_URL: user_input.get(CONF_SEARXNG_URL, "")},
                options={
                    CONF_SEARXNG_URL: user_input.get(CONF_SEARXNG_URL, ""),
                    CONF_ENABLED_TOOLS: user_input.get(
                        CONF_ENABLED_TOOLS, list(DEFAULT_ENABLED_TOOLS)
                    ),
                },
            )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_SEARXNG_URL, default=""): TextSelector(),
                    vol.Optional(
                        CONF_ENABLED_TOOLS, default=list(DEFAULT_ENABLED_TOOLS)
                    ): _tool_select(),
                }
            ),
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        return NabuInternetToolsOptionsFlow(config_entry)


class NabuInternetToolsOptionsFlow(config_entries.OptionsFlow):
    """Edit which tools are enabled and the SearXNG URL."""

    def __init__(self, entry: config_entries.ConfigEntry) -> None:
        self._entry = entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.FlowResult:
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        current = self._entry.options or self._entry.data
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_SEARXNG_URL, default=current.get(CONF_SEARXNG_URL, "")
                    ): TextSelector(),
                    vol.Optional(
                        CONF_ENABLED_TOOLS,
                        default=current.get(CONF_ENABLED_TOOLS, list(DEFAULT_ENABLED_TOOLS)),
                    ): _tool_select(),
                }
            ),
        )
