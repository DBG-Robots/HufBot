[English](README.md) | **Deutsch**

# HufBot

Ein U-förmiger Mecanum-Roboter, der um eine Eurobox herumfährt, sie am Kragen anhebt und zwischen seinen Armen transportiert. Gebaut vom Robotik-Wahlfach des Dietrich-Bonhoeffer-Gymnasiums.

![CAD-Modell des HufBot](docs/bilder/robot.png)

| | |
|---|---|
| Box | Eurobox 200 × 150 × 120 mm, quer |
| Hub | etwa 24 mm, zwei Leisten auf Kugellagern, 2 × MG996R |
| Trolley-Betrieb | zwei Riegel halten eine Box auf einem Trolley, 2 × MG996R |
| Antrieb | 4 × 60-mm-Mecanumräder direkt auf JGA25-371-Getriebemotoren |
| Rahmen | MakerBeam 10 × 10 mm, nur ganze Profile |
| Bleche | zwei Teile, Aluminium 5052, 2 mm |
| Druckteile | PETG und TPU, passen in 256 mm Bauraum |
| Rechner | Raspberry Pi 5 |
| Sensoren | 2 × RPLIDAR C1, gemeinsam ohne tote Richtung |

Die Werte stammen aus CAD-Modell und Rechnung.

## Animationen

| ![Lift](docs/bilder/lift.gif) | ![Turntable](docs/bilder/turntable.gif) |
|---|---|

Baugruppe, Druck- und Blechdateien gibt es im [aktuellen Release](https://github.com/DBG-Robots/HufBot/releases/latest).

## Innenleben

| Hub | Riegel |
|---|---|
| ![Hubmechanik](docs/bilder/lift-mechanism.gif) | ![Riegel](docs/bilder/latches.gif) |

![Elektronik](docs/bilder/electronics.png)

## Warum ein Hufeisen

Wer Boxen aus einem Gestell holt, braucht an jeder Station ein Gestell. HufBot fährt um die Box auf dem Boden herum, schiebt zwei Zungen unter den Kragen und hebt an. Die Box liegt innerhalb der Grundfläche zwischen den Rädern, der Schwerpunkt bleibt niedrig.

## Inhalt

| Pfad | Inhalt |
|---|---|
| [docs/](docs/README.md) | Modulseiten, Aufbau, Verdrahtung, Ergebnisse, Erfahrungen (Englisch) |
| [cad/](cad/README.de.md) | Druckdateien, Bleche, Baugruppe, Quellen |
| [BOM.md](BOM.md) | Stückliste ([CSV](BOM.csv), Englisch) |

## Sicherheit

Der Roboter fährt und hebt Lasten. Der Not-Aus muss Motoren und Servos stromlos schalten, der Akku muss abgesichert sein, und die Elektrik ist vor dem Betrieb von einer fachkundigen Person zu prüfen. Bei eingeschaltetem Roboter nicht in Hub und Riegel greifen.

## Lizenz

| Teil | Lizenz |
|---|---|
| Hardware-Dateien in `cad/` | [CERN-OHL-P-2.0](cad/LICENSE) |
| Dokumentation in `docs/` und die READMEs | [CC BY 4.0](docs/LICENSE) |
| Alles andere | [GPL-2.0](LICENSE) |
