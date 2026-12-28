# Electronics and wiring

![Position of the electronics, boards pulled apart](bilder/electronics.png)

## Boards

| Board | Task |
|---|---|
| Raspberry Pi 5 | computer |
| EduArt Kinematics Kit (adapter, motor controllers, power management, auxiliary supply) | motors, encoders, supply |
| EduArt Extension Shield | 2 lift and 2 latch servos (PWM) |
| Bus servo adapter | arm, if bus servos are used |

The Extension Shield drives the servos.

## Power

Battery, fuse close to the battery, then the loads. A battery up to about 146 × 36 × 68 mm fits the tray; it leaves through the rear window.

## Emergency stop

The stop button is a normally closed contact on the EduArt power electronics, which switch motor and servo power. It does not carry the motor current itself, and a broken wire stops the robot.

The toggle switch is for logic signals only.
