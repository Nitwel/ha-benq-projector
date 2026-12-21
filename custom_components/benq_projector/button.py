"""Buttons for commands whose state the projector does not report (blank, freeze)."""
from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import BenQConfigEntry, BenQCoordinator
from .entity import BenQEntity


@dataclass(frozen=True, kw_only=True)
class BenQButtonDescription(ButtonEntityDescription):
    command: str


BUTTONS = (
    BenQButtonDescription(key="blank", translation_key="blank", command="*blank=on#"),
    BenQButtonDescription(key="unblank", translation_key="unblank", command="*blank=off#"),
    BenQButtonDescription(key="freeze", translation_key="freeze", command="*freeze=on#"),
    BenQButtonDescription(key="unfreeze", translation_key="unfreeze", command="*freeze=off#"),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: BenQConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    async_add_entities(BenQButton(entry.runtime_data, d) for d in BUTTONS)


class BenQButton(BenQEntity, ButtonEntity):
    entity_description: BenQButtonDescription

    def __init__(self, coordinator: BenQCoordinator, description: BenQButtonDescription) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    async def async_press(self) -> None:
        await self.coordinator.async_command(self.entity_description.command)
