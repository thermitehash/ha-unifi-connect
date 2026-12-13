# Decisions

## 2026-12-13: v1.1.0, accept every UniFi Connect display model
- Upstream v1.0.2 filtered devices on `type.platform == "UC-Display-SE-21"`, so a UniFi Connect Display 13" got no entities.
- Changed to a prefix match on `UC-Display` (`const.is_display`). Assumption: all Connect displays share the same action IDs for power, sleep, brightness, volume and mode. Verified on a Display 13" after install; if a model rejects an action, the integration logs a warning and the entity state does not change.
- The Refresh Website button is now created for every display model too (upstream: SE 21 only).
- Kept domain `unifi_connect`, so an existing config entry from upstream keeps working after switching the Marketplace repo.
