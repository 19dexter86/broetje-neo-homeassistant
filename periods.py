"""Offline evaluation only. No imports from MQTT or serial drivers."""
from datetime import datetime, timedelta, timezone
from math import isfinite
from zoneinfo import ZoneInfo
from sqlite3 import connect

ZONE = ZoneInfo("Europe/Berlin")
KEYS = ("MP52", "MP53", "MP54", "MP55")


def stamp(dt):
    if dt.utcoffset() is None:
        raise ValueError("Zeitangabe mit Zeitzone erforderlich")
    return dt.timestamp()


def boundaries(now):
    stamp(now)
    local = now.astimezone(ZONE)
    day = local.replace(hour=0, minute=0, second=0, microsecond=0, fold=0)
    return dict(today=day, month=day.replace(day=1), year=day.replace(day=1, month=1),
                rolling365=now.astimezone(timezone.utc)-timedelta(days=365))


class Archive:
    """One local database per device, counter scale and data source."""
    def __init__(self, path):
        self.db = connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS samples(t REAL PRIMARY KEY, qh REAL, eh REAL, qw REAL, ew REAL, epoch INTEGER)")

    def add(self, date, data):
        t = stamp(date)
        values = tuple(float(data[k]) for k in KEYS)
        if not all(isfinite(x) and x >= 0 for x in values):
            raise ValueError("Zähler ungültig")
        with self.db:
            last = self.db.execute("SELECT * FROM samples ORDER BY t DESC LIMIT 1").fetchone()
            epoch = 0
            if last:
                if last[0] >= t:
                    raise ValueError("Zeitfolge prüfen")
                # Do not silently stitch a reset or a long data gap.
                epoch = last[5] + int(t-last[0] > 900 or any(a < b for a,b in zip(values,last[1:5])))
            self.db.execute("INSERT INTO samples VALUES(?,?,?,?,?,?)",(t,*values,epoch))

    def report(self, now):
        result = {}
        for label, start in boundaries(now).items():
            first = self.db.execute("SELECT * FROM samples WHERE t>=? AND t<=? ORDER BY t LIMIT 1",
                                    (stamp(start),stamp(now))).fetchone()
            last = self.db.execute("SELECT * FROM samples WHERE t<=? ORDER BY t DESC LIMIT 1",
                                   (stamp(now),)).fetchone()
            if (not first or not last or first[0]>=last[0] or first[0]-stamp(start)>300
                    or stamp(now)-last[0]>300 or first[5]!=last[5]):
                result[label] = None
                continue
            qh,eh,qw,ew = [b-a for a,b in zip(first[1:5],last[1:5])]
            result[label] = dict(start=datetime.fromtimestamp(first[0],ZONE).isoformat(),
                                 end=datetime.fromtimestamp(last[0],ZONE).isoformat(),
                                 heat_kwh=qh+qw, electricity_kwh=eh+ew,
                                 heating_kwh=qh, heating_el_kwh=eh, dhw_kwh=qw, dhw_el_kwh=ew,
                                 az=(qh+qw)/(eh+ew) if eh+ew else None,
                                 az_heating=qh/eh if eh else None, az_dhw=qw/ew if ew else None)
        return result

    def close(self):
        self.db.close()
