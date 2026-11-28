Only German integration at the Moment. Translation will be available soon

Getestet mit Homassistant 2026.9.4
Voraussetzungen:
-EcoWorthy Cubix 100 mit aktiver WLAN-Verbindung.
-MQTT Zugangsdaten des Akkus
-bekannte Device ID des Akkus

Installation:
1. Repository herunterladen  und entpacken.
2. Den Ordner custom_components/cubix_monitor in das Home-Assistant-Verzeichnis /config/custom_components/ kopieren.
3. Home Assistant neu starten.
4. Unter Einstellungen → Geräte & Dienste → Integration hinzufügen nach Meine Integration suchen und einrichten.

Funktionsweise:
Die Integration greift auf die MQTT Kommunikation des Akkus mit dem EcoWorthy Server zu und übersetzt diese zur Anzeige der folgenden Werte:
-Batteriegesundheit
-Batterieleistung
-Spannung
-Strom
-Ladezustand
-Spannung der einzelnen Zellen
-Zellspannung max.
-Zellspanung min.
-Zellspannnungsdifferenz


Verison History:
0.1.4: first functioning

0.1.3: second try

0.1.2: first try