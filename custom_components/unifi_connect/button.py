import logging

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, is_display, supports
from .entity import UnifiConnectEntity
from .hub import UnifiConnectHub

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up UniFi Connect buttons from config entry."""
    hub: UnifiConnectHub = hass.data[DOMAIN][entry.entry_id]
    entities: list[ButtonEntity] = []

    for device in hub.coordinator.data or []:
        if is_display(device) and supports(device, "refresh_website"):
            entities.append(ReloadWebButton(hub, device))

    async_add_entities(entities)


class ReloadWebButton(UnifiConnectEntity, ButtonEntity):
    """Button to reload the current web page."""

    def __init__(self, hub: UnifiConnectHub, device: dict):
        super().__init__(hub, device, "Reload Web Page", "reload_web")

    async def async_press(self) -> None:
        await self._perform("refresh_website")
        await self.coordinator.async_request_refresh()
