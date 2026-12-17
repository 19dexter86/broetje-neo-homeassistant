# Brötje BLW NEO 8 → Home Assistant

[Deutsch](README.de.md) · [MIT License](LICENSE)

A local, read-only Python gateway for the original **BLW NEO 8** air-to-water heat pump. It polls the Web3 controller over RS232 using [HtHeatpump](https://github.com/dstrigl/htheatpump) and publishes 33 measurements and states through MQTT Discovery. No NEO-RKM module or cloud service is required.

## Example dashboards

Illustrative layouts with synthetic readings. The gateway supplies sensors only. Dashboard configuration is site-specific.

![Heating and temperatures](docs/betrieb.png)
![Power and energy counters](docs/energie.png)

## Compatibility

The field installation used a Raspberry Pi 4, Raspberry Pi OS Lite 64-bit, Python 3.13, Web3 firmware `3.0.38K` (8744), X26 Modem COM, direct connection, 19200 baud, 8N1 with XON/XOFF. The public profile targets this firmware only. Other models, including the B variant, have not been tested.

The tested setup used an OIKWAN FT232RL RS232 adapter and a StarTech SCNM9FF2MBK null modem cable. This is a report of one installation, not a universal pinout. Have a qualified technician verify the connector, voltage levels, isolation, grounding and cable for your controller before connection. Never work in a live electrical cabinet. Serial port opening may change control line levels.

The application sends session login/logout, firmware and allowlisted measurement queries. No setting writes, fault resets or MQTT command handlers. Run one serial reader at a time.

## Setup

Use Python 3.11+ on Linux. For the optional service, install this directory at `/opt/neo-gateway` and create a dedicated `neo-gateway` account with serial access via the dialout group.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -v
.venv/bin/python -m serial.tools.list_ports -v
ls -l /dev/serial/by-id/
cp profile.example.toml profile.toml
```

Set `device` in the local copy to the stable by-id path and `broker` to a private or loopback IPv4 address. Leave the firmware and point definitions unchanged. After hardware verification, run one read-only test with no MQTT connection.

```sh
export PROFILE="$PWD/profile.toml"
export HARDWARE_CHECKED=yes
.venv/bin/python check.py
```

Check names, units and readings against the controller. For foreground operation, supply `MQTT_USER` and `MQTT_PASSWORD` through your environment or a secret manager, then run `.venv/bin/python gateway.py`. Never commit local settings or log output.

## Optional systemd service

Create a root-owned file at `/etc/broetje-neo.env` with mode 0600. Set PROFILE to the absolute path of your local profile, MQTT_USER and MQTT_PASSWORD to the credentials of a dedicated broker account, and HARDWARE_CHECKED to yes only after verification. Use one systemd environment assignment per line. Stop the foreground instance first.

```sh
sudo install -m 0644 neo.service /etc/systemd/system/neo.service
sudo systemctl daemon-reload
sudo systemctl enable --now neo.service
sudo journalctl -u neo.service -f
```

## Home Assistant

Enable MQTT Discovery. This gateway targets one heat pump per broker with fixed identifiers. It publishes retained discovery configuration under `homeassistant/`, states under `broetje/blw_neo8/` and an availability topic. The default pause is 120 seconds after each cycle. Use a trusted local network. MQTT transport is unencrypted. Restrict publish permissions to the gateway's own topics.

For the Energy dashboard, use **Strom gesamt** and **Aufnahmeleistung** as a single device. Adding both totals and component counters independently would double count. Sensor names are in German to match the controller. See [the point list](PARAMETERS.md).

## Scope and limitations

- Counter decreases are rejected during one process lifetime. Previous values are not persisted across restarts.
- Electrical and thermal power and COP were initially read at standby. Validate nonzero readings under load. Which auxiliary loads are included remains uncertain.
- `periods.py` is an optional standalone SQLite analysis module using Europe/Berlin time. It is not run by the publisher. Site-specific dashboards, automations and fault history are excluded.
- Independent community project. No affiliation with the equipment manufacturer. HtHeatpump is installed separately and is not bundled.
