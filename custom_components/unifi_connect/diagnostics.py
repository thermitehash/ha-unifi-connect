"""Diagnostics for UniFi Connect: what each display reports, secrets redacted."""
from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant

from .const import DOMAIN, supported_actions

TO_REDACT = {
    CONF_PASSWORD,
    CONF_USERNAME,
    "mac",
    "ip",
    "serial",
    "token",
    "wifiPassword",
    "password",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    hub = hass.data[DOMAIN][entry.entry_id]
    devices = hub.coordinator.data or []
    return {
        "entry": async_redact_data(dict(entry.data), TO_REDACT),
        "devices": [
            {
                "platform": (d.get("type") or {}).get("platform"),
                "supported_action_names": sorted(
                    (supported_actions(d) or {}).keys()
                ),
                "device": async_redact_data(d, TO_REDACT),
            }
            for d in devices
        ],
    }
