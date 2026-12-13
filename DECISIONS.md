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
