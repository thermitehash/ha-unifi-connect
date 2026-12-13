from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

import logging

from .const import DOMAIN, action_id

_LOGGER = logging.getLogger(__name__)


class UnifiConnectEntity(CoordinatorEntity):
    """Base entity for UniFi Connect devices."""

    def __init__(self, hub, device, name_suffix="", unique_suffix=""):
        super().__init__(hub.coordinator)
        self._hub = hub
        self._device_id = device["id"]
        device_name = device.get("name", f"UniFi Device {device['id']}")
        self._attr_name = f"{device_name} {name_suffix}" if name_suffix else device_name
        self._attr_unique_id = (
            f"{device['id']}_{unique_suffix}" if unique_suffix else device["id"]
        )
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device["id"])},
            name=device_name,
            manufacturer="Ubiquiti",
            model=device.get("type", {}).get("fullName", "Unknown"),
        )

    def _get_shadow(self) -> dict:
        """Get the current shadow state for this device from coordinator data."""
        for d in self.coordinator.data or []:
            if d["id"] == self._device_id:
                return d.get("shadow", {})
        return {}

    def _get_device(self) -> dict:
        for d in self.coordinator.data or []:
            if d["id"] == self._device_id:
                return d
        return {}

    async def _perform(self, action_name: str, args: dict | None = None) -> bool:
        """Send an action using the UUID this device reports for it."""
        uuid = action_id(self._get_device(), action_name)
        if uuid is None:
            _LOGGER.warning(
                "%s does not support action %s", self._device_id, action_name
            )
            return False
        return await self._hub.api.perform_action(
            self._device_id, uuid, action_name, args
        )
