"""Local MQTT publisher. Only verified points from a physical reader."""
import ipaddress
import json
import logging
import os
import threading
import time
from points import POINTS, convert
from probe import sample

ROOT = "broetje/blw_neo8"
STATUS = ROOT + "/availability"


def discovery(key, interval):
    label, kind, unit, state = POINTS[key]
    component = "binary_sensor" if kind in ("problem", "running") else "sensor"
    uid = "blw_neo8_" + key.lower()
    cfg = dict(name=label, unique_id=uid, state_topic=ROOT + "/" + key,
               availability_topic=STATUS, expire_after=interval*3,
               device=dict(identifiers=["broetje_blw_neo8"], name="Brötje BLW NEO 8",
                           manufacturer="Brötje", model="BLW NEO 8"),
               device_class=kind, unit_of_measurement=unit, state_class=state)
    return "homeassistant/" + component + "/" + uid + "/config", {
        k: v for k, v in cfg.items() if v is not None}


def main():
    if os.getenv("HARDWARE_CHECKED") != "yes":
        raise SystemExit("Hardware gesperrt")
    import tomllib
    with open(os.environ["PROFILE"], "rb") as f:
        cfg = tomllib.load(f)
    interval = cfg["interval"]
    points = cfg["verified"]
    host = ipaddress.IPv4Address(cfg["broker"])
    # Accept only RFC 1918 ranges and local loopback.
    a, b = host.packed[:2]
    if not (a in (10, 127) or (a == 172 and 16 <= b <= 31)
            or (a == 192 and b == 168)):
        raise ValueError("Lokaler Broker erforderlich")
    if type(interval) is not int or interval < 30 or not points:
        raise ValueError("Intervall oder Freigabeliste prüfen")
    for key, spec in points.items():
        convert(key, 0, spec["factor"])
        if not spec["name"]:
            raise ValueError(key)
    import paho.mqtt.client as mqtt
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="broetje_neo8")
    client.username_pw_set(os.environ["MQTT_USER"], os.environ["MQTT_PASSWORD"])
    client.will_set(STATUS, "offline", qos=1, retain=True)
    ready = threading.Event()

    def connected(c, userdata, flags, reason, properties):
        if reason.is_failure:
            logging.error("MQTT Anmeldung fehlgeschlagen")
            return
        c.publish(STATUS, "offline", qos=1, retain=True)
        for key in points:
            topic, payload = discovery(key, interval)
            c.publish(topic, json.dumps(payload), qos=1, retain=True)
        ready.set()

    def publish(topic, value, retain=False):
        result = client.publish(topic, value, qos=1, retain=retain)
        result.wait_for_publish(timeout=5)
        if not result.is_published():
            raise TimeoutError("MQTT")

    client.on_connect = connected
    client.on_disconnect = lambda *_: ready.clear()
    client.reconnect_delay_set(2, 60)
    client.connect_async(str(host), cfg.get("port", 1883), 60)
    client.loop_start()
    last = {}
    try:
        while True:
            if not ready.wait(30):
                logging.warning("Warte auf MQTT")
                continue
            try:
                version, rows = sample(cfg["device"], points)
                if str(version[0]) != cfg["firmware"]:
                    raise ValueError("Firmware prüfen")
                values = {}
                for key, row in rows.items():
                    spec = points[key]
                    if row["NAME"] != spec["name"]:
                        raise ValueError("Parametername prüfen " + key)
                    values[key] = convert(key, row["VAL"], spec["factor"], last.get(key))
                for key, value in values.items():
                    publish(ROOT + "/" + key, value)
                last.update(values)
                publish(STATUS, "online", True)
                logging.info("NEO06 MQTT OK %d MP31=%s", len(values), values["MP31"])
            except Exception:
                logging.exception("Messzyklus fehlgeschlagen")
                if ready.is_set():
                    client.publish(STATUS, "offline", qos=1, retain=True)
            time.sleep(interval)
    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
