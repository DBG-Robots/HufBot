**English** | [Deutsch](README.de.md)

# HufBot

A U-shaped mecanum robot that drives around a Eurobox, picks it up by its collar and carries it between its arms. Built by the robotics course of Dietrich-Bonhoeffer-Gymnasium.

![CAD model of HufBot](docs/bilder/robot.png)

| | |
|---|---|
| Box | Eurobox 200 × 150 × 120 mm, crosswise |
| Lift | about 24 mm, two rails on ball bearings, 2 × MG996R |
| Trolley mode | two latches hold a box on a trolley, 2 × MG996R |
| Drive | 4 × 60 mm mecanum wheels directly on JGA25-371 gear motors |
| Frame | MakerBeam 10 × 10 mm, whole profiles only, no cutting |
| Sheet metal | two parts, aluminium 5052, 2 mm |
| Printed parts | PETG and TPU, fit a 256 mm build volume |
| Computer | Raspberry Pi 5 |
| Sensors | 2 × RPLIDAR C1, no blind direction between them |

Values come from the CAD model and calculations.

## Animations

| ![Lift](docs/bilder/lift.gif) | ![Turntable](docs/bilder/turntable.gif) |
|---|---|

Download the assembly, print files and sheet metal files from the [latest release](https://github.com/DBG-Robots/HufBot/releases/latest).

## Inside

| Lift | Latches |
|---|---|
| ![Lift mechanism](docs/bilder/lift-mechanism.gif) | ![Latches](docs/bilder/latches.gif) |

![Electronics](docs/bilder/electronics.png)

## Why a horseshoe

Picking a box up from a rack needs a rack at every station. HufBot drives around a box standing on the floor, slides two tongues under its collar and lifts. The box sits inside the footprint, between the wheels, and keeps the centre of mass low.

## What you can reuse

| Module | Idea |
|---|---|
| [Lift](docs/modules/lift.md) | linear motion from ball bearings running on MakerBeam, no linear rails |
| [Latches and funnel](docs/modules/latches.md) | the pull of a trolley goes into the frame, not into the servo |
| [Frame and sheet metal](docs/modules/frame.md) | one bent hood replaces four panels and stiffens the frame |
| [Drive](docs/modules/drive.md) | motor holders that need no plate |
| [Sensors and top deck](docs/modules/sensors.md) | two LiDARs at different corners, reserve holes for later parts |

## Contents

| Path | Contents |
|---|---|
| [docs/](docs/README.md) | module pages, build instructions, wiring, results, lessons |
| [cad/](cad/README.md) | print files, sheet metal files, assembly, sources |
| [BOM.md](BOM.md) | bill of materials ([CSV](BOM.csv)) |
| [tools/](tools) | picture and animation renderer, release script |

## Releases

```bash
tools/release.sh v1.0 path/to/HufBot.step
```

Publishing a release attaches the print and sheet metal files and renders all pictures and animations in `docs/bilder/` from the STEP assembly.

## Safety

The robot moves and lifts loads. Fit the emergency stop so that it removes motor and servo power, fuse the battery, and have the electrical system checked by a qualified person before operation. Keep hands clear of the lift and latches while powered.

## License

| Part | License |
|---|---|
| Hardware design files in `cad/` | [CERN-OHL-P-2.0](cad/LICENSE) |
| Documentation in `docs/` and the READMEs | [CC BY 4.0](docs/LICENSE) |
| Everything else | [GPL-2.0](LICENSE) |
