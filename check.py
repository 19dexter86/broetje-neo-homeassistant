"""One physical sample. No MQTT."""
import tomllib
from probe import sample
from points import convert

import os
if __name__ != "__main__" or os.getenv("HARDWARE_CHECKED") != "yes":
    raise SystemExit("Verify the hardware before running this check")
with open(os.environ["PROFILE"], "rb") as f:
    cfg=tomllib.load(f)
points=cfg['verified']
if len(points)!=33:
    raise ValueError('Profil prüfen')
version,rows=sample(cfg['device'],points)
if version!=('3.0.38K',8744):
    raise ValueError(version)
for k,s in points.items():
    row=rows[k]
    if row['NAME']!=s['name']:
        raise ValueError((k,row['NAME']))
    print(k,row['NAME'],convert(k,row['VAL'],s['factor']))
print('33 Datenpunkte geprüft. Keine Veröffentlichung.')
