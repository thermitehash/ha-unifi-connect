"""Media player for UniFi Connect displays: pick HA media from the media browser.

Choosing a file in Home Assistant's media browser (Media panel, or the
"Play media" picker in automations) sends the display a signed local URL for
it through the display's own load_website action. No paths to type.
"""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components import media_source
from homeassistant.components.media_player import (
    BrowseMedia,
    MediaPlayerEntity,
    MediaPlayerEntityFeature,
    MediaPlayerState,
    async_process_play_media_url,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, is_display, supports
from .entity import UnifiConnectEntity
from .hub import UnifiConnectHub

_LOGGER = logging.getLogger(__name__)

# Media the display's web view can show directly.
SHOWABLE_PREFIXES = ("image/", "video/", "audio/")


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    hub: UnifiConnectHub = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        DisplayMediaPlayer(hub, device)
        for device in hub.coordinator.data or []
        if is_display(device) and supports(device, "load_website")
    )


class DisplayMediaPlayer(UnifiConnectEntity, MediaPlayerEntity):
    """Shows local media (or any web page) on a UniFi Connect display."""

    _attr_media_image_remotely_accessible = False

    def __init__(self, hub: UnifiConnectHub, device: dict):
        super().__init__(hub, device, "Media", "media")

    @property
    def supported_features(self) -> MediaPlayerEntityFeature:
        device = self._get_device()
        features = MediaPlayerEntityFeature.BROWSE_MEDIA | MediaPlayerEntityFeature.PLAY_MEDIA
        if supports(device, "display_on", "display_off"):
            features |= MediaPlayerEntityFeature.TURN_ON | MediaPlayerEntityFeature.TURN_OFF
        if supports(device, "switch"):
            features |= MediaPlayerEntityFeature.STOP
        if supports(device, "volume"):
            features |= MediaPlayerEntityFeature.VOLUME_SET
        return features

    @property
    def state(self) -> MediaPlayerState:
        shadow = self._get_shadow()
        if not shadow.get("display", True):
            return MediaPlayerState.OFF
        if shadow.get("mode") == "web":
            return MediaPlayerState.PLAYING
        return MediaPlayerState.ON

    @property
    def media_content_id(self) -> str | None:
        shadow = self._get_shadow()
        if shadow.get("mode") != "web":
            return None
        return shadow.get("currentHomePage") or None

    @property
    def volume_level(self) -> float | None:
        shadow = self._get_shadow()
        if "volume" not in shadow:
            return None
        vmax = (self._get_device().get("featureFlags", {}).get("volume") or {}).get("max", 40) or 40
        return max(0.0, min(1.0, shadow["volume"] / vmax))

    async def async_turn_on(self) -> None:
        await self._perform("display_on")
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        await self._perform("display_off")
        await self.coordinator.async_request_refresh()

    async def async_media_stop(self) -> None:
        """Leave the web page and go back to the display's app mode."""
        await self._perform("switch", {"mode": "app"})
        await self.coordinator.async_request_refresh()

    async def async_set_volume_level(self, volume: float) -> None:
        vmax = (self._get_device().get("featureFlags", {}).get("volume") or {}).get("max", 40) or 40
        await self._perform("volume", {"value": int(round(volume * vmax))})
        await self.coordinator.async_request_refresh()

    async def async_browse_media(
        self, media_content_type: str | None = None, media_content_id: str | None = None
    ) -> BrowseMedia:
        return await media_source.async_browse_media(
            self.hass,
            media_content_id,
            content_filter=lambda item: item.media_content_type.startswith(
                SHOWABLE_PREFIXES
            ),
        )

    async def async_play_media(
        self, media_type: str, media_id: str, **kwargs: Any
    ) -> None:
        if media_source.is_media_source_id(media_id):
            play_item = await media_source.async_resolve_media(
                self.hass, media_id, self.entity_id
            )
            media_id = play_item.url
        # Signed, absolute URL on HA's local address so the display can load it.
        url = async_process_play_media_url(self.hass, media_id)
        await self._perform("load_website", {"url": url})
        await self.coordinator.async_request_refresh()
