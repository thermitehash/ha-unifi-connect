# Changelog

## v1.2.0 (2026-12-13)
- Auto-discovery: UniFi Dream Machine consoles (UDM, Pro, SE, Pro Max) announced over SSDP show up under Settings > Devices & services > Discovered with the host filled in. You still enter the local account and password.
- Adding the same console twice is refused (already configured).
- Only shows controls a display actually supports: each display's own `supportedActions` list decides which switches, sliders, selects, URL field and buttons appear.
- Sends each action with the UUID the display reports for it (fixes HTTP 400 on Display 13" power off).
- Diagnostics download: per display, its platform, supported action names and redacted device data.

## v1.1.0 (2026-12-13)
- Support all UniFi Connect display models, not only the Display SE 21 (tested on Display 13").
- Fork metadata: documentation and issue tracker point to thermitehash/ha-unifi-connect.
