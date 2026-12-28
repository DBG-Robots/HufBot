# Lift

![Seen from below](../bilder/underside.png)

![Lift moving the box](../bilder/lift.gif)

## Principle

Two lift rails, one in each arm, move straight up and down beside the box. Each carries a tongue that reaches under the collar of the Eurobox. The rails run on 624 ball bearings along MakerBeam posts, so no linear rails or shafts are needed.

## Drive

![Lever, pin and lift rail](../bilder/lift-mechanism.gif)

![Parts of one lift side, rail shown see-through](../bilder/lift-parts.png)

Each rail has its own MG996R. A printed lever on a metal servo horn moves a bearing in a slot of the rail. At the top the bearing rests at the end of the slot, 12° past the highest point of the lever, so the weight holds the position. The two servos turn in opposite directions and are commanded together.

| Quantity | Value |
|---|---|
| Stroke at the box | about 24 mm |
| Servo travel in the model | -70° to 102° |
| Tongue overlap under the collar | 6.4 mm per side |
| Floor clearance of the tongue | 4 mm |

## Servo torque

The lever with radius $r = 13$ mm moves a pin in a horizontal slot, so only the vertical component reaches the rail. With $\varphi$ measured from the highest point:

$$z(\varphi) = r\cos\varphi \qquad \tau(\varphi) = F\,\left|\frac{dz}{d\varphi}\right| = F\,r\,|\sin\varphi|$$

The stroke from $\varphi = -160^\circ$ to $12^\circ$ is $r(\cos 12^\circ - \cos 160^\circ) \approx 25$ mm. The torque peaks at $|\varphi| = 90^\circ$ with $\tau_\mathrm{max} = F r$.

A box of mass $m$ shared by both sides, plus a rail of mass $m_r$, gives $F = (m/2 + m_r)\,g$. With $m = 2$ kg and $m_r = 0.1$ kg:

$$F = 1.1 \cdot 9.81 = 10.8\ \mathrm{N} \qquad \tau_\mathrm{max} = 10.8 \cdot 0.013 = 0.14\ \mathrm{Nm} = 1.4\ \mathrm{kg\,cm}$$

The MG996R is rated for a stall torque of about 9.4 kg cm at 4.8 V, a factor of 6.5 above this. Rolling friction of the bearings and uneven load between the sides are not included.

At the top the lever rests $12^\circ$ past dead centre. The load then pushes it against the end of the slot with $\tau = F r \sin 12^\circ \approx 0.03$ Nm, so the box stays up without relying on the servo.

## Adjustment

The roller arms have 1 mm slots to set each rail straight. A slot in front of the front post sets the play in the driving direction. The rear and front bearings lock the rail against pitching, and a lift-off stop limits outward tipping to 0.3 mm.

## Tongues and other boxes

Only the tongue depends on the box. TPU strips, fixed with double-sided tape, give grip.

| Box | Setup | Estimated load |
|---|---|---|
| 200 × 150, crosswise | short tongues | about 2 kg |
| 300 × 200, lengthwise | long tongues, latches open, held by friction | about 1 kg |

A 400 × 300 box does not fit.

## Printing

Print the rails lying on their box face and the tongues flat, so that the layers run in the bending direction. Use PETG: PLA creeps under the permanent load.
