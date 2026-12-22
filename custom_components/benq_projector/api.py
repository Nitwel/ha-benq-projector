"""Client for BenQ projectors speaking BenQ text commands over TCP (default port 8000).

The projector only answers reliably when commands share one connection, and roughly every
second new connection is dead from the start. Each batch of commands therefore opens one
session, checks it with a harmless power query and reconnects if it stays silent.
"""
from __future__ import annotations

import asyncio
import re
from dataclasses import dataclass

DEFAULT_PORT = 8000

_REPLY = re.compile(rb"\*[A-Z0-9]+=[^#]*#|Block item|Illegal format")
_CONNECT_TIMEOUT = 3
_REPLY_TIMEOUT = 3
_ATTEMPTS = 4


class BenQError(Exception):
    """Projector unreachable or not answering."""


@dataclass
class BenQStatus:
    power: bool
    source: str | None = None
    muted: bool | None = None
    lamp_hours: int | None = None
    lamp_mode: str | None = None


def _value(reply: str | None) -> str | None:
    """'*SOUR=HDMI#' -> 'HDMI'; None for 'Block item' and no reply."""
    if reply and "=" in reply:
        return reply.split("=", 1)[1].rstrip("#")
    return None


class _Session:
    def __init__(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        self._reader = reader
        self._writer = writer

    async def send(self, cmd: str) -> str | None:
        self._writer.write(f"\r{cmd}\r".encode())
        await self._writer.drain()
        data = b""
        loop = asyncio.get_running_loop()
        end = loop.time() + _REPLY_TIMEOUT
        while not _REPLY.search(data):
            remaining = end - loop.time()
            if remaining <= 0:
                return None
            try:
                chunk = await asyncio.wait_for(self._reader.read(512), remaining)
            except asyncio.TimeoutError:
                return None
            if not chunk:
                return None
            data += chunk
        return _REPLY.search(data).group(0).decode()

    async def close(self) -> None:
        self._writer.close()
        try:
            await self._writer.wait_closed()
        except OSError:
            pass


class BenQProjector:
    def __init__(self, host: str, port: int = DEFAULT_PORT) -> None:
        self.host = host
        self.port = port
        self._lock = asyncio.Lock()

    async def _open(self, attempts: int = _ATTEMPTS) -> tuple[_Session, str]:
        last_error: Exception | None = None
        for attempt in range(attempts):
            if attempt:
                await asyncio.sleep(1)
            try:
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection(self.host, self.port), _CONNECT_TIMEOUT
                )
            except (OSError, asyncio.TimeoutError) as err:
                last_error = err
                continue
            # Discard the greeting bytes the projector sends on connect
            await asyncio.sleep(0.3)
            try:
                await asyncio.wait_for(reader.read(512), 0.1)
            except asyncio.TimeoutError:
                pass
            session = _Session(reader, writer)
            power = await session.send("*pow=?#")
            if power and "=" in power:
                return session, power
            await session.close()
        raise BenQError(
            f"Projector at {self.host}:{self.port} did not answer"
            + (f" ({last_error})" if last_error else "")
        )

    async def run(self, *commands: str) -> list[str | None]:
        """Send commands over one checked session; returns the raw replies."""
        async with self._lock:
            session, _ = await self._open()
            try:
                return [await session.send(cmd) for cmd in commands]
            finally:
                await session.close()

    async def status(self, attempts: int = 2) -> BenQStatus:
        """Read the state. Polls use fewer connection attempts than commands."""
        async with self._lock:
            session, power = await self._open(attempts)
            try:
                if _value(power) != "ON":
                    return BenQStatus(power=False)
                source = _value(await session.send("*sour=?#"))
                mute = _value(await session.send("*mute=?#"))
                hours = _value(await session.send("*ltim=?#"))
                mode = _value(await session.send("*lampm=?#"))
            finally:
                await session.close()
        return BenQStatus(
            power=True,
            source=source,
            muted=None if mute is None else mute == "ON",
            lamp_hours=int(hours) if hours and hours.isdigit() else None,
            lamp_mode=mode,
        )
