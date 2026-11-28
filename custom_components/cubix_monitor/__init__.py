
"""ECO-WORTHY Cubix Monitor integration."""

import logging
import re

import paho.mqtt.client as mqtt

from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import (
    DOMAIN,
    CONF_USERNAME,
    CONF_PASSWORD,
    CONF_DEVICE_ID,
    DEFAULT_HOST,
    DEFAULT_PORT,
    DEFAULT_DEVICE_ID,
    TOPICS,
)
from .decoder import decode_payload

_LOGGER = logging.getLogger(__name__)


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Set up integration from configuration.yaml."""

    yaml_config = config.get(DOMAIN)

    if yaml_config is None:
        return True

    data = {
        CONF_HOST: yaml_config.get(CONF_HOST, DEFAULT_HOST),
        CONF_PORT: yaml_config.get(CONF_PORT, DEFAULT_PORT),
        CONF_USERNAME: yaml_config.get(CONF_USERNAME, ""),
        CONF_PASSWORD: yaml_config.get(CONF_PASSWORD, ""),
        CONF_DEVICE_ID: yaml_config.get(
            CONF_DEVICE_ID,
            DEFAULT_DEVICE_ID,
        ),
    }

    device_id = str(data[CONF_DEVICE_ID]).strip().upper()

    if not re.fullmatch(r"[A-F0-9]{12}", device_id):
        _LOGGER.error("Ungültige ECO-WORTHY Geräte-ID.")
        return False

    try:
        data[CONF_PORT] = int(data[CONF_PORT])
        if not 1 <= data[CONF_PORT] <= 65535:
            raise ValueError("Invalid MQTT port")
    except (TypeError, ValueError):
        _LOGGER.error("Ungültiger MQTT-Port.")
        return False

    if not str(data[CONF_HOST]).strip():
        _LOGGER.error("Der MQTT-Broker ist nicht angegeben.")
        return False

    data[CONF_DEVICE_ID] = device_id

    # Start the import flow in the background.
    # Do not wait for config-entry setup inside async_setup.
    hass.async_create_task(
        _async_import_config(hass, data)
    )

    return True


async def _async_import_config(
    hass: HomeAssistant,
    data: dict,
) -> None:
    """Import YAML configuration as a config entry."""

    try:
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": "import"},
            data=data,
        )

        if result.get("type") == "abort":
            _LOGGER.info(
                "ECO-WORTHY Cubix ist bereits eingerichtet."
            )

    except Exception:
        _LOGGER.exception(
            "Fehler beim Import der ECO-WORTHY YAML-Konfiguration."
        )


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> bool:
    """Set up an imported or manually configured entry."""

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name="ECO-WORTHY Cubix",
        update_interval=None,
    )

    host = entry.data[CONF_HOST]
    port = entry.data[CONF_PORT]
    username = entry.data.get(CONF_USERNAME, "")
    password = entry.data.get(CONF_PASSWORD, "")
    device_id = entry.data[CONF_DEVICE_ID]

    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id=f"ha_cubix_{device_id}",
        protocol=mqtt.MQTTv311,
    )

    if username:
        client.username_pw_set(username, password)

    def update_coordinator(decoded):
        """Update coordinator safely on the HA event loop."""

        merged = dict(coordinator.data or {})
        merged.update(decoded)

        coordinator.async_set_updated_data(merged)

    def on_connect(
        client,
        userdata,
        flags,
        reason_code,
        properties,
    ):
        """Subscribe only to the two device-specific topics."""

        if reason_code.is_failure:
            _LOGGER.error(
                "ECO-WORTHY MQTT-Verbindung fehlgeschlagen: %s",
                reason_code,
            )
            return

        _LOGGER.info(
            "Mit ECO-WORTHY MQTT-Broker verbunden."
        )

        for topic_template in TOPICS:
            topic = topic_template.format(
                device_id=device_id
            )
            client.subscribe(topic, qos=0)

            _LOGGER.info(
                "ECO-WORTHY Topic abonniert: %s",
                topic,
            )

       def on_message(client, userdata, message):
        """Process incoming battery telemetry."""

        decoded = decode_payload(message.payload)

        if decoded:
            # Paho runs in a background thread.
            # Schedule the update explicitly on the HA event loop.
            hass.loop.call_soon_threadsafe(
                update_coordinator,
                decoded,
            )

    def on_disconnect(
        client,
        userdata,
        disconnect_flags,
        reason_code,
        properties,
    ):
        """Log broker disconnects."""

        _LOGGER.warning(
            "ECO-WORTHY MQTT-Verbindung getrennt: %s",
            reason_code,
        )

    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect

    # Store objects before starting the MQTT background thread.
    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = {
        "coordinator": coordinator,
        "client": client,
    }

    try:
        client.connect_async(
            host,
            port,
            keepalive=60,
        )
        client.loop_start()

    except Exception:
        hass.data[DOMAIN].pop(entry.entry_id, None)
        _LOGGER.exception(
            "ECO-WORTHY MQTT-Verbindung konnte nicht gestartet werden."
        )
        raise

    await hass.config_entries.async_forward_entry_setups(
        entry,
        ["sensor"],
    )

    _LOGGER.info(
        "ECO-WORTHY Cubix Integration eingerichtet."
    )

    return True


async def async_unload_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> bool:
    """Unload integration."""

    unload_ok = await hass.config_entries.async_unload_platforms(
        entry,
        ["sensor"],
    )

    if unload_ok:
        data = hass.data[DOMAIN].pop(entry.entry_id)
        client = data["client"]

        client.disconnect()
        client.loop_stop()

    return unload_ok
