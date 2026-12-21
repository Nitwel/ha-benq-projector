# BenQ Projector for Home Assistant

Controls BenQ projectors over the network using BenQ's own text commands on TCP port 8000. You get more than with the built-in PJLink integration, which only covers power, input and mute.

Tested with a **BenQ MW721**. Other networked BenQ projectors that accept the same `*pow=on#`-style commands on port 8000 may work too.

## What you get

| Entity | What it does |
| --- | --- |
| Media player | Power on/off, input (HDMI, VGA 1, VGA 2, Video, S-Video, Network), mute, volume up/down |
| Buttons | Blank screen, unblank screen, freeze image, unfreeze image |
| Sensors | Lamp hours and lamp mode (these update only while the projector is on) |

The projector doesn't report its volume, blank or freeze state, so these are buttons rather than switches.

## Installation (HACS)

1. In HACS, open the menu (⋮) → **Custom repositories**.
2. Add `https://github.com/Nitwel/ha-benq-projector` with the type **Integration**.
3. Install **BenQ Projector** and restart Home Assistant.
4. Go to **Settings → Devices & services → Add integration → BenQ Projector** and enter the projector's IP address. The port defaults to 8000.

## Projector setup

- Connect the projector to the network by cable and give it a fixed IP address, either in its network menu or as a DHCP reservation in your router.
- Turn on network standby in the projector's menu (the exact path depends on the model). Otherwise the network port switches off in standby and Home Assistant can't turn the projector back on.

## Notes

- About every second new connection to the projector is dead from the start. The integration detects this and reconnects, so a command can take about 5 seconds instead of under 1.
- The projector rejects commands while it's warming up or cooling down. Home Assistant shows an error in that case.
- The integration and PJLink use different ports, so you can keep the PJLink integration as well.
