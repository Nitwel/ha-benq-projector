"""Constants for the BenQ Projector integration."""
from datetime import timedelta

DOMAIN = "benq_projector"
SCAN_INTERVAL = timedelta(seconds=30)

# Projector source code -> name shown in Home Assistant
SOURCES = {
    "HDMI": "HDMI",
    "RGB": "VGA 1",
    "RGB2": "VGA 2",
    "VID": "Video",
    "SVID": "S-Video",
    "NETWORK": "Network",
}
