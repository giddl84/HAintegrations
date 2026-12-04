
"""Sensors for ECO-WORTHY Cubix Monitor."""

from homeassistant.components.sensor import (
    SensorEntity,
    SensorDeviceClass,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    UnitOfElectricPotential,
    UnitOfElectricCurrent,
    UnitOfPower,
    UnitOfTemperature,
)
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
)

from .const import DOMAIN


async def async_setup_entry(
    hass,
    entry,
    async_add_entities,
):
    """Set up Cubix sensors."""

    coordinator = hass.data[DOMAIN][entry.entry_id][
        "coordinator"
    ]

    entities = [
        CubixSensor(
            coordinator,
            entry,
            "voltage",
            "Batteriespannung",
            "voltage",
            SensorDeviceClass.VOLTAGE,
            UnitOfElectricPotential.VOLT,
        ),
        CubixSensor(
            coordinator,
            entry,
            "current",
            "Batteriestrom",
            "current",
            SensorDeviceClass.CURRENT,
            UnitOfElectricCurrent.AMPERE,
        ),
        CubixSensor(
            coordinator,
            entry,
            "power",
            "Batterieleistung",
            "power",
            SensorDeviceClass.POWER,
            UnitOfPower.WATT,
        ),
        CubixSensor(
            coordinator,
            entry,
            "soc",
            "Ladezustand",
            "soc",
            SensorDeviceClass.BATTERY,
            PERCENTAGE,
        ),
        CubixSensor(
            coordinator,
            entry,
            "soh",
            "Batteriegesundheit",
            "soh",
            None,
            PERCENTAGE,
        ),
        CubixSensor(
            coordinator,
            entry,
            "cell_min",
            "Zellspannung Minimum",
            "cell_min",
            SensorDeviceClass.VOLTAGE,
            UnitOfElectricPotential.VOLT,
        ),
        CubixSensor(
            coordinator,
            entry,
            "cell_max",
            "Zellspannung Maximum",
            "cell_max",
            SensorDeviceClass.VOLTAGE,
            UnitOfElectricPotential.VOLT,
        ),
        CubixSensor(
            coordinator,
            entry,
            "cell_delta",
            "Zellspannungsdifferenz",
            "cell_delta",
            SensorDeviceClass.VOLTAGE,
            UnitOfElectricPotential.VOLT,
        ),

        # Temperature sensors
        CubixSensor(
            coordinator,
            entry,
            "mos_temperature",
            "MOS-Temperatur",
            "mos_temperature",
            SensorDeviceClass.TEMPERATURE,
            UnitOfTemperature.CELSIUS,
        ),
        CubixSensor(
            coordinator,
            entry,
            "ambient_temperature",
            "Umgebungstemperatur",
            "ambient_temperature",
            SensorDeviceClass.TEMPERATURE,
            UnitOfTemperature.CELSIUS,
        ),
        CubixSensor(
            coordinator,
            entry,
            "temp_max",
            "Maximale Temperatur",
            "temp_max",
            SensorDeviceClass.TEMPERATURE,
            UnitOfTemperature.CELSIUS,
        ),
        CubixSensor(
            coordinator,
            entry,
            "temp_min",
            "Minimale Temperatur",
            "temp_min",
            SensorDeviceClass.TEMPERATURE,
            UnitOfTemperature.CELSIUS,
        ),
        CubixSensor(
            coordinator,
            entry,
            "temp_max_sensor",
            "Fühler mit maximaler Temperatur",
            "temp_max_sensor",
            None,
            None,
            state_class=None,
        ),
        CubixSensor(
            coordinator,
            entry,
            "temp_min_sensor",
            "Fühler mit minimaler Temperatur",
            "temp_min_sensor",
            None,
            None,
            state_class=None,
        ),
    ]

    for cell_number in range(1, 17):
        entities.append(
            CubixSensor(
                coordinator,
                entry,
                f"cell_{cell_number}",
                f"Zelle {cell_number}",
                "cells",
                SensorDeviceClass.VOLTAGE,
                UnitOfElectricPotential.VOLT,
                cell_number=cell_number,
            )
        )

    async_add_entities(entities)


class CubixSensor(
    CoordinatorEntity,
    SensorEntity,
):
    """Representation of a Cubix sensor."""

    def __init__(
        self,
        coordinator,
        entry,
        unique_suffix,
        name,
        key,
        device_class,
        native_unit,
        cell_number=None,
        state_class=SensorStateClass.MEASUREMENT,
    ):
        super().__init__(coordinator)

        self._key = key
        self._cell_number = cell_number

        device_id = entry.data["device_id"]

        self._attr_name = name
        self._attr_unique_id = (
            f"{device_id}_{unique_suffix}"
        )

        self._attr_has_entity_name = True
        self._attr_device_class = device_class
        self._attr_native_unit_of_measurement = native_unit

        self._attr_state_class = state_class

        self._attr_device_info = {
            "identifiers": {
                (DOMAIN, device_id)
            },
            "name": "ECO-WORTHY Cubix 100",
            "manufacturer": "ECO-WORTHY",
            "model": "Cubix 100",
        }

    @property
    def available(self):
        """Only report available after receiving telemetry."""

        return (
            self.coordinator.data is not None
            and self.native_value is not None
        )

    @property
    def native_value(self):
        """Return the sensor value."""

        data = self.coordinator.data or {}

        if self._cell_number is not None:
            cells = data.get("cells")

            if not cells or len(cells) < self._cell_number:
                return None

            return cells[self._cell_number - 1]

        return data.get(self._key)
