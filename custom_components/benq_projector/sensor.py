"""Sensors: lamp hours and lamp mode (only known while the projector is on)."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import EntityCategory, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import BenQStatus
from .coordinator import BenQConfigEntry, BenQCoordinator
from .entity import BenQEntity


@dataclass(frozen=True, kw_only=True)
class BenQSensorDescription(SensorEntityDescription):
    value: Callable[[BenQStatus], str | int | None]


SENSORS = (
    BenQSensorDescription(
        key="lamp_hours",
        translation_key="lamp_hours",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.HOURS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
        value=lambda s: s.lamp_hours,
    ),
    BenQSensorDescription(
        key="lamp_mode",
        translation_key="lamp_mode",
        entity_category=EntityCategory.DIAGNOSTIC,
        value=lambda s: s.lamp_mode,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: BenQConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    async_add_entities(BenQSensor(entry.runtime_data, d) for d in SENSORS)


class BenQSensor(BenQEntity, SensorEntity):
    entity_description: BenQSensorDescription

    def __init__(self, coordinator: BenQCoordinator, description: BenQSensorDescription) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description
        self._last: str | int | None = None

    @property
    def native_value(self) -> str | int | None:
        # Keep the last known value while the projector is off (it only reports these when on)
        value = self.entity_description.value(self.coordinator.data)
        if value is not None:
            self._last = value
        return self._last
