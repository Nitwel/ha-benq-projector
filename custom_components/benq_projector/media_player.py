"""Media player: power, source, mute, volume steps."""
from __future__ import annotations

from homeassistant.components.media_player import (
    MediaPlayerDeviceClass,
    MediaPlayerEntity,
    MediaPlayerEntityFeature,
    MediaPlayerState,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import SOURCES
from .coordinator import BenQConfigEntry
from .entity import BenQEntity

SOURCE_CODES = {name: code for code, name in SOURCES.items()}


async def async_setup_entry(
    hass: HomeAssistant, entry: BenQConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    async_add_entities([BenQMediaPlayer(entry.runtime_data, "media_player")])


class BenQMediaPlayer(BenQEntity, MediaPlayerEntity):
    _attr_name = None
    _attr_device_class = MediaPlayerDeviceClass.TV
    _attr_source_list = list(SOURCES.values())
    _attr_supported_features = (
        MediaPlayerEntityFeature.TURN_ON
        | MediaPlayerEntityFeature.TURN_OFF
        | MediaPlayerEntityFeature.SELECT_SOURCE
        | MediaPlayerEntityFeature.VOLUME_MUTE
        | MediaPlayerEntityFeature.VOLUME_STEP
    )

    @property
    def state(self) -> MediaPlayerState:
        return MediaPlayerState.ON if self.coordinator.data.power else MediaPlayerState.OFF

    @property
    def source(self) -> str | None:
        code = self.coordinator.data.source
        return SOURCES.get(code, code) if code else None

    @property
    def is_volume_muted(self) -> bool | None:
        return self.coordinator.data.muted

    async def async_turn_on(self) -> None:
        await self.coordinator.async_command("*pow=on#")

    async def async_turn_off(self) -> None:
        await self.coordinator.async_command("*pow=off#")

    async def async_select_source(self, source: str) -> None:
        await self.coordinator.async_command(f"*sour={SOURCE_CODES[source].lower()}#")

    async def async_mute_volume(self, mute: bool) -> None:
        await self.coordinator.async_command(f"*mute={'on' if mute else 'off'}#")

    async def async_volume_up(self) -> None:
        await self.coordinator.async_command("*vol=+#")

    async def async_volume_down(self) -> None:
        await self.coordinator.async_command("*vol=-#")
