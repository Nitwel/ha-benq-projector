"""Polls the projector."""
from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import BenQError, BenQProjector, BenQStatus
from .const import DOMAIN, SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)

BenQConfigEntry = ConfigEntry["BenQCoordinator"]


class BenQCoordinator(DataUpdateCoordinator[BenQStatus]):
    def __init__(self, hass: HomeAssistant, entry: BenQConfigEntry, client: BenQProjector) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=SCAN_INTERVAL,
        )
        self.client = client

    async def _async_update_data(self) -> BenQStatus:
        try:
            return await self.client.status()
        except BenQError as err:
            raise UpdateFailed(str(err)) from err

    async def async_command(self, *commands: str) -> None:
        """Send commands, then refresh the state."""
        try:
            replies = await self.client.run(*commands)
        except BenQError as err:
            raise HomeAssistantError(str(err)) from err
        for cmd, reply in zip(commands, replies):
            if reply in ("Block item", "Illegal format"):
                # e.g. while warming up / cooling down, or not supported by this model
                raise HomeAssistantError(f"Projector rejected {cmd}: {reply}")
        await self.async_request_refresh()
