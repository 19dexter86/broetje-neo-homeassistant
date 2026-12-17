"""Read one selected data point or firmware. Never connects to MQTT."""
import argparse
import time
import re
from points import POINTS


def command(key):
    if key not in POINTS:
        raise ValueError(key)
    return key[:2] + ",NR=" + key[2:]


def parse(key, response):
    prefix = command(key) + ","
    if not response.startswith(prefix):
        raise ValueError("Falscher Datenpunkt " + key)
    fields = {}
    for part in response[len(prefix):].split(","):
        k, sep, v = part.partition("=")
        if sep:
            if k in fields:
                raise ValueError("Doppeltes Feld")
            fields[k] = v
    if not fields.get("NAME") or not re.fullmatch(r"[+-]?[0-9]+(?:[.][0-9]+)?", fields.get("VAL", "")):
        raise ValueError("Unbekanntes Antwortformat " + key)
    return fields


def read(hp, keys):
    keys = tuple(keys)
    allowed = frozenset(command(k) for k in keys) | {"LIN", "LOUT", "SP,NR=9"}
    send = hp.send_request

    def guarded(cmd):
        if cmd not in allowed:
            raise PermissionError("Befehl gesperrt")
        send(cmd)

    hp.send_request = guarded
    hp.reconnect = lambda: None  # avoid reconnect on failed single login
    try:
        with hp:
            hp.login(update_param_limits=False, max_retries=0)
            try:
                version = hp.get_version()
                if version != ("3.0.38K", 8744):
                    raise ValueError(version)
                data = {}
                for key in keys:
                    time.sleep(0.7)
                    hp.send_request(command(key))
                    data[key] = parse(key, hp.read_response())
                return version, data
            finally:
                hp.logout()
    finally:
        hp.send_request = send


def sample(device, keys):
    if not re.fullmatch(r"/dev/serial/by-id/[A-Za-z0-9_.:+-]+", device) or device.endswith("/.."):
        raise ValueError("Stabilen USB-Gerätepfad prüfen")
    from importlib.metadata import version
    if version("htheatpump") != "1.3.2":
        raise RuntimeError("Bibliotheksversion vor Einsatz prüfen")
    from htheatpump.htheatpump import HtHeatpump
    return read(HtHeatpump(device=device, baudrate=19200, exclusive=True, timeout=3, write_timeout=3), keys)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--device")
    p.add_argument("--point", choices=sorted(POINTS))
    p.add_argument("--hardware-checked", action="store_true")
    a = p.parse_args()
    if not a.hardware_checked or not a.device:
        p.error("Kein Zugriff ohne geprüfte Hardware und Gerätepfad")
    print(sample(a.device, [a.point] if a.point else []))
