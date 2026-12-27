# Sensors and top deck

![From above](../bilder/top.png)

## LiDAR coverage

Two RPLIDAR C1 sit on opposite corners. Blocked sectors in driving pose (0° front, 90° right):

| LiDAR | Scan plane above floor | Blocked by the arm | Blocked by the other LiDAR |
|---|---|---|---|
| front left | 181 mm | 130° to 150° | 118° to 127° |
| rear right | 178 mm | 255° to 290° | 298° to 307° |

The sectors do not overlap. On circles of 0.3, 0.5 and 1 m around the centre and far away, at least one sensor sees every direction. Closer range, cables and other arm poses are not part of this calculation. Remove the own-body sectors from each scan before SLAM.

Each LiDAR is fixed with 4 × M2.5 from below, at most 4 mm deep.

## Controls on the deck

| Part | Cutout |
|---|---|
| Emergency stop, latching, normally closed | 19.2 mm round |
| Toggle switch | 12.0 × 29.2 mm |
| Status LED | 6 mm |
| Push button | 16.2 mm |

The emergency stop must stay below the scan planes: at most 30 mm above the deck, and it needs up to 36 mm below.

## Arm

The deck carries the pattern of the model's arm base and slots for an SO-101 arm (with the printed adapter).
