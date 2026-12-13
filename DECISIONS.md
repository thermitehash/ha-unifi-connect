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
