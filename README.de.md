# Brötje BLW NEO 8 mit Home Assistant verbinden

[English](README.md) · [33 Datenpunkte](PARAMETERS.md) · [MIT-Lizenz](LICENSE)

Das Gateway liest den Web3-Regler über RS232 mit [HtHeatpump](https://github.com/dstrigl/htheatpump) aus. Home Assistant erkennt die 33 Messwerte und Zustände über MQTT Discovery. Der Betrieb erfolgt lokal ohne Cloud oder NEO-RKM. Das Gateway ändert keine Einstellungen, quittiert keine Fehler und nimmt keine MQTT-Steuerbefehle entgegen.

## Dashboard-Beispiele

Die beiden Demo-Ansichten zeigen eine mögliche Anordnung der Sensoren mit frei erfundenen Werten. Das Gateway liefert die Daten. Dein Dashboard erstellst du selbst.

![Heizbetrieb und Temperaturen mit Beispieldaten](docs/betrieb.png)
![Leistung und Zählerstände mit Beispieldaten](docs/energie.png)

## Getestete Anlage

- Originale BLW NEO 8 mit Web3-Firmware **3.0.38K (8744)**. Das Profil gilt nur für diese Firmware. Die B-Variante ist ungetestet.
- Raspberry Pi 4 mit Raspberry Pi OS Lite 64 Bit und Python 3.13
- X26 Modem COM, Direktverbindung mit 19200 Baud, 8N1 und XON/XOFF
- OIKWAN FT232RL USB-RS232-Adapter und StarTech SCNM9FF2MBK Nullmodemkabel

**Vor dem Anschluss** muss eine Fachkraft Steckerbelegung, Pegel, galvanische Trennung, Erdung und Kabel für deinen Regler prüfen. Die getestete Kombination gilt nur für diese Anlage. Arbeite niemals am unter Spannung stehenden Schaltschrank. Schon das Öffnen des seriellen Ports kann Steuerleitungen umschalten. Verwende nur einen Leser gleichzeitig.

## Installation und erster Test

Wechsle unter Linux mit Python ab 3.11 in das entpackte Projektverzeichnis.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -v
.venv/bin/python -m serial.tools.list_ports -v
ls -l /dev/serial/by-id/
cp profile.example.toml profile.toml
```

Trage in der lokalen Kopie bei `device` den stabilen by-id-Pfad und bei `broker` eine private IPv4-Adresse oder die Loopback-Adresse ein. Lass Firmware und Messpunktdefinitionen unverändert. Starte nach der Hardwareprüfung den Lesetest ohne MQTT.

```sh
export PROFILE="$PWD/profile.toml"
export HARDWARE_CHECKED=yes
.venv/bin/python check.py
```

Vergleiche Namen, Einheiten und Werte mit dem Regler. Setze danach `MQTT_USER` und `MQTT_PASSWORD` über die Umgebung oder einen Passwortmanager und starte `.venv/bin/python gateway.py`. Halte lokale Einstellungen, Zugangsdaten und Protokolle aus Git heraus.

## Home Assistant

Aktiviere MQTT Discovery. Das Gateway verwendet feste Kennungen für eine Wärmepumpe pro Broker. Es veröffentlicht die Discovery-Konfiguration dauerhaft unter `homeassistant/` sowie Zustände und Verfügbarkeit unter `broetje/blw_neo8/`. Nach jedem Durchlauf pausiert es standardmäßig 120 Sekunden. MQTT ist unverschlüsselt. Nutze ein vertrauenswürdiges lokales Netz und beschränke die Schreibrechte des Gateway-Kontos auf seine Topics.

Im Energie-Dashboard gehören **Strom gesamt** und **Aufnahmeleistung** zu einem Gerät. Wenn du zusätzlich die Teilzähler für Heizung und Warmwasser als eigene Verbraucher einbindest, zählst du den Verbrauch doppelt.

## Optionaler Autostart mit systemd

Installiere das Projekt samt virtueller Umgebung unter `/opt/neo-gateway`. Lege das Dienstkonto `neo-gateway` mit Zugriff über die Gruppe `dialout` an. Erstelle als root die Datei `/etc/broetje-neo.env` mit Modus 0600. Setze darin je Zeile eine Variable im Format `NAME=Wert`. Du brauchst `PROFILE` mit absolutem Profilpfad, `MQTT_USER`, `MQTT_PASSWORD` und nach erfolgter Prüfung `HARDWARE_CHECKED=yes`. Beende vorher den manuellen Prozess.

```sh
sudo install -m 0644 neo.service /etc/systemd/system/neo.service
sudo systemctl daemon-reload
sudo systemctl enable --now neo.service
sudo journalctl -u neo.service -f
```

## Grenzen und Lizenz

- Das Gateway verwirft sinkende Zählerstände innerhalb eines Programmlaufs. Beim Neustart gehen die Vergleichswerte verloren.
- Leistung und COP wurden zunächst im Stillstand ausgelesen. Prüfe die Werte unter Last. Welche Nebenverbraucher die Stromzähler erfassen, ist noch offen.
- Das separate SQLite-Modul `periods.py` wertet Zeiträume in der Zeitzone Europe/Berlin aus. Es läuft unabhängig vom MQTT-Prozess. Individuelle Automationen und Fehlerhistorie sind nicht enthalten.

Unabhängiges Community-Projekt unter der [MIT-Lizenz](LICENSE). HtHeatpump wird separat installiert. Für Abhängigkeiten gelten die jeweiligen Lizenzen. Weitere technische Details findest du im [Praxisbericht zu Issue #683](https://github.com/dstrigl/htheatpump/issues/683).
