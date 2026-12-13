from homeassistant.const import Platform

DOMAIN = "unifi_connect"

DEFAULT_PORT = 443
DEFAULT_REFRESH_INTERVAL = 30

CONF_HOST = "host"
CONF_USERNAME = "username"
CONF_PASSWORD = "password"
CONF_PORT = "port"
CONF_CONTROLLER_TYPE = "controller_type"

CONTROLLER_UDMP = "Unifi Dream Machine (inc Pro)"
CONTROLLER_OTHER = "Other Unifi Controllers"

PLATFORMS = [
    Platform.SWITCH,
    Platform.SELECT,
    Platform.NUMBER,
    Platform.TEXT,
    Platform.BUTTON,
    Platform.MEDIA_PLAYER,
]

DEVICE_PLATFORM_SE21 = "UC-Display-SE-21"
# Every UniFi Connect display model (SE 21, 13", 21", 27", ...) reports a
# platform starting with this prefix and shares the same action IDs.
DEVICE_PLATFORM_DISPLAY_PREFIX = "UC-Display"


def is_display(device: dict) -> bool:
    """True when the Connect device is any UniFi Connect display."""
    platform = (device.get("type") or {}).get("platform") or ""
    return platform.startswith(DEVICE_PLATFORM_DISPLAY_PREFIX)

# Action IDs for the UniFi Connect API
ACTION_REFRESH_WEBSITE = "416cef71-50b4-4983-91cc-e6d8dcb82505"
ACTION_BRIGHTNESS = "521c3110-8f8e-400a-a06f-a529093c7a1c"
ACTION_VOLUME = "26f1b4d8-9fea-4a7c-94a5-daf70e84cd5b"
ACTION_MODE_SWITCH = "cc9396fc-fa01-4e23-b4f1-f7d031bb0bd3"
ACTION_LAUNCH_APP = "06f76de3-68a0-40ad-a6ab-1c7f352e05b1"
ACTION_DISPLAY_ON = "06ad25d0-b087-46de-8e9b-7b18339e7238"
ACTION_DISPLAY_OFF = "ea959362-c56f-4932-ab8b-0f512a93460c"
ACTION_ENABLE_AUTO_ROTATE = "45b05072-edc0-4bd3-a549-41e4e6b66f86"
ACTION_DISABLE_AUTO_ROTATE = "b016c8c9-53d4-4619-8f8e-45d52b361589"
ACTION_ENABLE_AUTO_RELOAD = "5e2b821b-af11-4e6f-a408-46bb31ed95b4"
ACTION_DISABLE_AUTO_RELOAD = "9e02c64d-4579-4cc0-9932-26da78bdecdd"
ACTION_ENABLE_SLEEP = "263e9332-4f5c-4966-95a1-15febb80fb9f"
ACTION_DISABLE_SLEEP = "b2c11736-50cc-4aa9-926a-feab64322bfb"
ACTION_ENABLE_AUTO_SLEEP = "4b723196-e4d7-4b64-935b-07efc34b9b2f"
ACTION_DISABLE_AUTO_SLEEP = "2cd90d8a-edff-4fe8-b941-130d6b0a3f02"
ACTION_LOAD_WEBSITE = "2d047a97-9882-43f0-b953-88309c0669a8"


# Fallback action IDs by name, used only when a device does not report its own
# supportedActions (older firmware). Names match the Connect API action names.
KNOWN_ACTION_IDS: dict[str, str] = {
    "refresh_website": ACTION_REFRESH_WEBSITE,
    "brightness": ACTION_BRIGHTNESS,
    "volume": ACTION_VOLUME,
    "switch": ACTION_MODE_SWITCH,
    "launch_app": ACTION_LAUNCH_APP,
    "display_on": ACTION_DISPLAY_ON,
    "display_off": ACTION_DISPLAY_OFF,
    "enable_auto_rotate": ACTION_ENABLE_AUTO_ROTATE,
    "disable_auto_rotate": ACTION_DISABLE_AUTO_ROTATE,
    "enable_auto_reload": ACTION_ENABLE_AUTO_RELOAD,
    "disable_auto_reload": ACTION_DISABLE_AUTO_RELOAD,
    "enable_sleep": ACTION_ENABLE_SLEEP,
    "disable_sleep": ACTION_DISABLE_SLEEP,
    "enable_memorize_playlist": ACTION_ENABLE_AUTO_SLEEP,
    "disable_memorize_playlist": ACTION_DISABLE_AUTO_SLEEP,
    "load_website": ACTION_LOAD_WEBSITE,
}


def _find_supported_list(device: dict) -> list | None:
    """Return the device's supportedActions list, wherever firmware puts it."""
    candidates = [device]
    for key in ("type", "typeFK"):
        info = device.get(key)
        if isinstance(info, dict):
            category = info.get("category")
            if isinstance(category, dict):
                candidates.append(category)
            candidates.append(info)
    flags = device.get("featureFlags")
    if isinstance(flags, dict):
        candidates.append(flags)
    for candidate in candidates:
        supported = candidate.get("supportedActions")
        if isinstance(supported, list) and supported:
            return supported
    return None


def supported_actions(device: dict) -> dict[str, str] | None:
    """Map action name -> action UUID as the device reports it.

    Returns None when the device reports no supportedActions at all; callers
    then fall back to KNOWN_ACTION_IDS.
    """
    supported = _find_supported_list(device)
    if supported is None:
        return None
    actions: dict[str, str] = {}
    for action in supported:
        if isinstance(action, dict) and action.get("name") and action.get("id"):
            actions[action["name"]] = action["id"]
    return actions or None


def action_id(device: dict, name: str) -> str | None:
    """UUID to send for action `name` on this device, or None if unsupported."""
    actions = supported_actions(device)
    if actions is None:
        return KNOWN_ACTION_IDS.get(name)
    return actions.get(name)


def supports(device: dict, *names: str) -> bool:
    """True when the device supports every named action."""
    return all(action_id(device, name) for name in names)
