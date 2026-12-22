"""Constants for the BenQ Projector integration."""
from datetime import timedelta

DOMAIN = "benq_projector"
# The projector's network module is fragile: poll gently.
SCAN_INTERVAL = timedelta(seconds=60)
# While it doesn't answer, wait longer between checks (doubling), up to this.
MAX_BACKOFF = timedelta(minutes=10)
# It ignores commands for about 90 s while booting or shutting down.
POWER_SETTLE_SECONDS = 90

# Projector source code -> name shown in Home Assistant
SOURCES = {
    "HDMI": "HDMI",
    "RGB": "VGA 1",
    "RGB2": "VGA 2",
    "VID": "Video",
    "SVID": "S-Video",
    "NETWORK": "Network",
}
