# Decisions

## 2026-12-13: v1.1.0, accept every UniFi Connect display model
- Upstream v1.0.2 filtered devices on `type.platform == "UC-Display-SE-21"`, so a UniFi Connect Display 13" got no entities.
- Changed to a prefix match on `UC-Display` (`const.is_display`). Assumption: all Connect displays share the same action IDs for power, sleep, brightness, volume and mode. Verified on a Display 13" after install; if a model rejects an action, the integration logs a warning and the entity state does not change.
- The Refresh Website button is now created for every display model too (upstream: SE 21 only).
- Kept domain `unifi_connect`, so an existing config entry from upstream keeps working after switching the Marketplace repo.

## 2026-12-13: v1.2.0, SSDP auto-discovery
- HA's own `unifi_discovery` scanner hands consoles only to a fixed list of core integrations, so a custom integration can't subscribe to it. Used manifest `ssdp` matchers instead, the same Dream Machine `modelDescription` values HA core uses.
- Discovery fills in the host only. Credentials can't be discovered: the user still enters a local-only account.
- Unique ID = console serial number (or UDN) from SSDP; entries made before v1.2.0 are matched by host so the console isn't offered again.
- Cloud Gateways and other consoles that don't announce these SSDP descriptions are not discovered; manual add still works.

## 2026-12-13: v1.2.0, entities follow each display's supportedActions
- The Connect API lists `supportedActions` (name + UUID) per device; firmware puts it at the top level, under `type`/`type.category`, `typeFK`, or `featureFlags`. All are checked.
- Action UUIDs differ between models (the Display 13" rejected the SE 21's display_off UUID with HTTP 400), so actions are sent with the device's own UUID, looked up by name.
- An entity is created only if every action it needs is supported. When a device reports no supportedActions at all, the old hardcoded SE 21 UUIDs are used and every entity is created, as before.
- Existing entity unique IDs are unchanged. Entities for unsupported actions stop being created; their old registry rows show as unavailable and can be deleted from the device page.

## 2026-12-13: v1.3.0, local media through a media player
- Heather asked to point the display at local media without finding paths. A media_player entity gives HA's own media browser as the picker (Media panel, media cards, automations' Play media).
- Playback = the display's load_website action with a signed absolute HA URL (async_process_play_media_url), so it works without auth on the display. Browsing is filtered to image/video/audio.
- Stop = `switch` to mode `app` (the Display 13" returns to the HA app). Turn on/off and volume reuse display_on/off and volume, gated on supportedActions.
- Evidence the 13" shows web pages: after a test load_website, its mode left the advertised list (select read unknown) until switched back to app.
