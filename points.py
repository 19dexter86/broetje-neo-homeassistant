"""Point catalogue. Only entries in the selected profile are queried."""
import math

# Label, HA device class, unit, state class
POINTS = {}
for key, label in zip("MP0 MP2 MP3 MP4 MP5".split(),
                      ("Außen", "Warmwasser", "Vorlauf", "Rücklauf", "Puffer")):
    POINTS[key] = (label, "temperature", "°C", "measurement")
for key, label in zip("MP52 MP53 MP54 MP55 MP75 MP84".split(),
                      ("Wärme Heizung", "Strom Heizung", "Wärme Warmwasser",
                       "Strom Warmwasser", "Strom gesamt", "Wärme gesamt")):
    POINTS[key] = (label, "energy", "kWh", "total_increasing")
POINTS.update(
    MP9=('Sauggas', 'temperature', '°C', 'measurement'),
    MP12=('Verdampfung', 'temperature', '°C', 'measurement'),
    MP13=('Kondensation', 'temperature', '°C', 'measurement'),
    MP15=('Heißgas', 'temperature', '°C', 'measurement'),
    MP20=('Niederdruck', 'pressure', 'bar', 'measurement'),
    MP21=('Hochdruck', 'pressure', 'bar', 'measurement'),
    MP22=('Heizkreispumpe', 'running', None, None),
    MP24=('Ventilator', 'running', None, None),
    MP29=('Zirkulationspumpe WW', 'running', None, None),
    MP1=("Außen verzögert", "temperature", "°C", "measurement"),
    MP83=("Aufnahmeleistung", "power", "W", "measurement"),
    MP89=("Heizleistung", "power", "W", "measurement"),
    MP92=("COP", None, None, "measurement"),
    MP30=("Verdichter", "running", None, None),
    MP31=("Störung", "problem", None, None),
    MP56=("Verdichteranforderung Code", None, None, None),
    SP10=("Verdichterstatus Code", None, None, None),
    SP13=("Betriebsart Code", None, None, None),
    MP41=("Verdichterstarts", None, None, "total_increasing"),
    SP375=("Verdichterstarts WW", None, None, "total_increasing"),
    SP171=("Laufzeit WW", "duration", "h", "total_increasing"),
    SP172=("Laufzeit Heizung", "duration", "h", "total_increasing"),
    SP173=("Laufzeit gesamt", "duration", "h", "total_increasing"),
)


def convert(key, raw, factor, previous=None):
    _, kind, _, state = POINTS[key]
    if not math.isfinite(factor) or factor <= 0:
        raise ValueError(key)
    value = float(raw) * factor
    if not math.isfinite(value):
        raise ValueError(key)
    if kind in ("running", "problem"):
        if factor != 1 or value not in (0, 1):
            raise ValueError(key)
        return "ON" if value else "OFF"
    if state == "total_increasing" and (value < 0 or
            (previous is not None and value < previous)):
        raise ValueError("Zählerrückgang " + key)
    if kind == "pressure" and not 0 <= value <= (18 if key == "MP20" else 40):
        raise ValueError(key)
    if kind == "temperature" and not -70 <= value <= (150 if key == "MP15" else 120):
        raise ValueError(key)
    return round(value, 6)


def period_ratio(start, end):
    """Same metering boundary at both timestamps. No reset allowed."""
    for k in ("MP52", "MP53", "MP54", "MP55"):
        if not math.isfinite(start[k]) or not math.isfinite(end[k]) or not 0 <= start[k] <= end[k]:
            return None
    diff = {k: end[k] - start[k] for k in ("MP52", "MP53", "MP54", "MP55")}
    power = diff["MP53"] + diff["MP55"]
    return (diff["MP52"] + diff["MP54"]) / power if power else None
