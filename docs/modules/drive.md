# Drive

![Right side](../bilder/side.png)

Four 60 mm mecanum wheels sit directly on JGA25-371 gear motors with encoders (12 V, about 110 rpm). There is no transmission stage.

## Motor holders

The front holders bolt straight under four frame points. The rear holders bolt through the floor plate, and a 1.5 mm TPU pad clamps the motor against the sheet. Each holder clamps the gearbox and has an end face with two M3 × 5 in arc slots (17 mm spacing, 7 mm collar), which lock the motor against turning and sliding and allow 30° of adjustment.

Gearbox variants differ between sellers. Print one holder and check the hole spacing before printing all four.

## Wheels

Use two left and two right wheels with a hub that fits the motor shaft (4 mm D shaft). Check the load rating against the finished mass including box and arm, and check the hub length against the track of the model before buying.

Mecanum odometry drifts, mostly when strafing and turning. Fuse it with an IMU and correct the pose with the LiDARs.
