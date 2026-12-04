"""Cubix telemetry connectivity."""
from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    async_add_entities([CubixConnectivity(coordinator, entry)])


class CubixConnectivity(CoordinatorEntity, BinarySensorEntity):
    _attr_has_entity_name = True
    _attr_name = "Verbindungsstatus"
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    def __init__(self, coordinator, entry):
        super().__init__(coordinator)
        device_id = entry.data["device_id"]
        self._attr_unique_id = f"{device_id}_connectivity"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, device_id)},
            "name": "ECO-WORTHY Cubix 100",
            "manufacturer": "ECO-WORTHY",
            "model": "Cubix 100",
        }

    @property
    def is_on(self):
        return bool((self.coordinator.data or {}).get("online"))
