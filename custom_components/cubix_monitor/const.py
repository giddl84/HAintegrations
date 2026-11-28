"""Constants for the ECO-WORTHY Cubix Monitor."""

DOMAIN = "cubix_monitor"

CONF_HOST = "host"
CONF_PORT = "port"
CONF_USERNAME = "username"
CONF_PASSWORD = "password"
CONF_DEVICE_ID = "device_id"

DEFAULT_HOST = "47.254.32.119"
DEFAULT_PORT = 1883
"""DEFAULT_DEVICE_ID = "xxxxxxxxxxxx" """

TOPICS = (
    "/bms_wifi/{device_id}/device/passthrough",
    "/bms_wifi/{device_id}/plat/passthrough/reply",
)