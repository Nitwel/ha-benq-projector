"""Polls the projector."""
from __future__ import annotations

import dataclasses
import logging
import time
from datetime import datetime

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import BenQError, BenQProjector, BenQStatus
from .const import DOMAIN, MAX_BACKOFF, POWER_SETTLE_SECONDS, SCAN_INTERVAL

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
        self._failures = 0
        self._quiet_until = 0.0

    async def _async_update_data(self) -> BenQStatus:
        # Leave the projector alone while it boots or shuts down
        if self.data is not None and time.monotonic() < self._quiet_until:
            return self.data
        try:
            status = await self.client.status()
        except BenQError as err:
            # Back off: 2, 4, 8 ... minutes, so a struggling projector isn't hammered
            self._failures += 1
            self.update_interval = min(SCAN_INTERVAL * 2**self._failures, MAX_BACKOFF)
            raise UpdateFailed(str(err)) from err
        if self._failures:
            self._failures = 0
            self.update_interval = SCAN_INTERVAL
        return status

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

        power = next((c for c in commands if c in ("*pow=on#", "*pow=off#")), None)
        if power is None:
            await self.async_request_refresh()
            return
        # Show the new power state right away and poll again once the projector has settled
        on = power == "*pow=on#"
        self._quiet_until = time.monotonic() + POWER_SETTLE_SECONDS
        self.async_set_updated_data(dataclasses.replace(self.data or BenQStatus(power=on), power=on))
        unsub = async_call_later(self.hass, POWER_SETTLE_SECONDS + 1, self._async_settled)
        if self.config_entry:
            self.config_entry.async_on_unload(unsub)

    async def _async_settled(self, _now: datetime) -> None:
        await self.async_request_refresh()
