# BLW NEO 8 · Web3 3.0.38K

| ID | Controller name | Home Assistant | Output | Factor |
|---|---|---|---|---:|
| MP0 | Temp. Aussen | Außen | °C | 1.0 |
| MP1 | Temp. Aussen verzoegert | Außen verzögert | °C | 1.0 |
| MP2 | Temp. Brauchwasser | Warmwasser | °C | 1.0 |
| MP3 | Temp. Vorlauf | Vorlauf | °C | 1.0 |
| MP4 | Temp. Ruecklauf | Rücklauf | °C | 1.0 |
| MP5 | Temp. Pufferspeicher | Puffer | °C | 1.0 |
| MP52 | WMZ_Heizung (kWh) | Wärme Heizung | kWh | 1.0 |
| MP53 | Stromz_Heizung (kWh) | Strom Heizung | kWh | 1.0 |
| MP54 | WMZ_Brauchwasser (kWh) | Wärme Warmwasser | kWh | 1.0 |
| MP55 | Stromz_Brauchwasser (kWh) | Strom Warmwasser | kWh | 1.0 |
| MP75 | Stromz_Gesamt (kWh): | Strom gesamt | kWh | 1.0 |
| MP83 | Stromz_Leistung (W): | Aufnahmeleistung | W | 1.0 |
| MP84 | WMZ_Gesamt (kWh) | Wärme gesamt | kWh | 1.0 |
| MP89 | WMZ_Leistung (kW) | Heizleistung | W | 1000.0 |
| MP92 | COP | COP | numeric | 1.0 |
| MP30 | Verdichter | Verdichter | running | 1.0 |
| MP31 | Stoerung | Störung | problem | 1.0 |
| MP56 | Verdichteranforderung | Verdichteranforderung Code | numeric | 1.0 |
| MP41 | BSZ Verdichter Schaltungen | Verdichterstarts | numeric | 1.0 |
| SP375 | BSZ Verdichter Schaltung WW | Verdichterstarts WW | numeric | 1.0 |
| SP171 | BSZ Verdichter Betriebsst. WW | Laufzeit WW | h | 1.0 |
| SP172 | BSZ Verdichter Betriebsst. HKR | Laufzeit Heizung | h | 1.0 |
| SP173 | BSZ Verdichter Betriebsst. ges | Laufzeit gesamt | h | 1.0 |
| SP10 | Verdichter_Status | Verdichterstatus Code | numeric | 1.0 |
| MP9 | Temp. Sauggas | Sauggas | °C | 1.0 |
| MP12 | Temp. Verdampfung | Verdampfung | °C | 1.0 |
| MP13 | Temp. Kondensation | Kondensation | °C | 1.0 |
| MP15 | Temp. Heissgas | Heißgas | °C | 1.0 |
| MP20 | Niederdruck (bar) | Niederdruck | bar | 1.0 |
| MP21 | Hochdruck (bar) | Hochdruck | bar | 1.0 |
| MP22 | Heizkreispumpe | Heizkreispumpe | running | 1.0 |
| MP24 | EQ Pumpe (Ventilator) | Ventilator | running | 1.0 |
| MP29 | Zirkulationspumpe WW | Zirkulationspumpe WW | running | 1.0 |

MP89 is converted from kW to W. MP83 is already in W. MP24 reports a binary state, not RPM. MP31 is the current fault flag.
