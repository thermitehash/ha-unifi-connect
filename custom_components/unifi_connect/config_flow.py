from __future__ import annotations

from typing import Any
from urllib.parse import urlparse

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_create_clientsession

try:  # HA 2025.1+
    from homeassistant.helpers.service_info.ssdp import SsdpServiceInfo
except ImportError:  # pragma: no cover - older cores
    from homeassistant.components.ssdp import SsdpServiceInfo

from .api import UnifiConnectAPI
from .const import (
    DOMAIN,
    CONF_HOST,
    CONF_USERNAME,
    CONF_PASSWORD,
    CONF_PORT,
    CONF_CONTROLLER_TYPE,
    DEFAULT_PORT,
    CONTROLLER_UDMP,
    CONTROLLER_OTHER,
)

DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOST): str,
        vol.Required(CONF_USERNAME): str,
        vol.Required(CONF_PASSWORD): str,
        vol.Optional(CONF_PORT, default=DEFAULT_PORT): int,
        vol.Required(CONF_CONTROLLER_TYPE, default=CONTROLLER_UDMP): vol.In(
            [CONTROLLER_UDMP, CONTROLLER_OTHER]
        ),
    }
)


class UnifiConnectConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for UniFi Connect."""

    VERSION = 1

    def __init__(self) -> None:
        self._discovered_host: str | None = None

    async def async_step_ssdp(self, discovery_info: SsdpServiceInfo) -> FlowResult:
        """Handle a UniFi OS console found by SSDP."""
        host = urlparse(discovery_info.ssdp_location or "").hostname
        if not host:
            return self.async_abort(reason="cannot_connect")

        upnp = discovery_info.upnp or {}
        serial = upnp.get("serialNumber") or discovery_info.ssdp_udn
        if serial:
            await self.async_set_unique_id(str(serial).lower())
            self._abort_if_unique_id_configured(updates={CONF_HOST: host})
        # Entries created before discovery have no unique_id: match on host.
        self._async_abort_entries_match({CONF_HOST: host})

        self._discovered_host = host
        name = upnp.get("modelDescription") or upnp.get("friendlyName") or "UniFi"
        self.context["title_placeholders"] = {"name": name, "host": host}
        return await self.async_step_user()

    async def async_step_user(self, user_input: dict | None = None) -> FlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            self._async_abort_entries_match({CONF_HOST: user_input[CONF_HOST]})
            session = async_create_clientsession(self.hass, verify_ssl=False)
            api = UnifiConnectAPI(
                host=user_input[CONF_HOST],
                username=user_input[CONF_USERNAME],
                password=user_input[CONF_PASSWORD],
                port=user_input.get(CONF_PORT, DEFAULT_PORT),
                controller_type=user_input.get(CONF_CONTROLLER_TYPE, CONTROLLER_UDMP),
                session=session,
            )
            if await api.login():
                return self.async_create_entry(
                    title=user_input[CONF_HOST], data=user_input
                )
            errors["base"] = "cannot_connect"

        suggested: dict[str, Any] = dict(user_input or {})
        if self._discovered_host and CONF_HOST not in suggested:
            suggested[CONF_HOST] = self._discovered_host
        suggested.pop(CONF_PASSWORD, None)

        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(DATA_SCHEMA, suggested),
            errors=errors,
        )
