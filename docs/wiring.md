# Electronics and wiring

![Position of the electronics, boards pulled apart](bilder/electronics.png)

## Boards

| Board | Task |
|---|---|
| Raspberry Pi 5 | computer |
| EduArt Kinematics Kit (adapter, motor controllers, power management, auxiliary supply) | motors, encoders, supply |
| Servo driver | 2 lift and 2 latch servos (PWM) |
| Bus servo adapter | arm, if bus servos are used |

The servos need their own 5 to 6 V supply sized for their stall current, with a common ground.

## Power

Battery, fuse close to the battery, then the loads. A battery up to about 146 × 36 × 68 mm fits the tray; it leaves through the rear window.

## Emergency stop

The stop button is a normally closed contact in the coil circuit of a relay or contactor that switches motor and servo power. It must not carry the motor current itself. Fit a flyback diode across the coil. A broken wire then stops the robot.

The toggle switch is for logic signals only.
