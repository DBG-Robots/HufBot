"""Renders the pictures and animations from the STEP assembly.

    python3 tools/render.py HufBot.step

The STEP file is in mm, z up, front towards -y, floor at z = 0, with the lift in the top position.
"""
import re
import sys
import tempfile
from pathlib import Path

import cascadio
import numpy as np
import trimesh
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / 'docs' / 'bilder'
BACKGROUND = np.array([0.98, 0.98, 0.98])
STROKE = 24.0
# parts that move with the lift; rollers only if they sit on a roller arm
LIFTED = r'^(Hubleiste|Zunge|Zungengummi|Rollenarm|Referenzbox)'
LEVER_SWEEP = 172.0
LATCH_SWEEP = 60.0


def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)


def load(step):
    with tempfile.TemporaryDirectory() as tmp:
        glb = str(Path(tmp) / 'model.glb')
        cascadio.step_to_glb(str(step), glb, tol_linear=0.2, tol_angular=0.5)
        scene = trimesh.load(glb)
    parts = []
    for node in scene.graph.nodes_geometry:
        transform, name = scene.graph[node]
        mesh = scene.geometry[name]
        vertices = trimesh.transform_points(mesh.vertices, transform) * 1000
        rgb = np.asarray(mesh.visual.material.baseColorFactor[:3], float) / 255
        parts.append((node, vertices, np.asarray(mesh.faces), srgb(rgb)))
    return parts


def lifted(parts):
    arms = [(v.min(0) - 8, v.max(0) + 8) for n, v, _, _ in parts if n.startswith('Rollenarm')]
    names = set()
    for name, v, _, _ in parts:
        centre = (v.min(0) + v.max(0)) / 2
        on_arm = name.startswith('Rolle:') and any((centre >= lo).all() and (centre <= hi).all() for lo, hi in arms)
        if re.match(LIFTED, name) or on_arm:
            names.add(name)
    if not any(n.startswith('Hubleiste') for n in names):
        sys.exit('No lift rail found. Adjust LIFTED in tools/render.py.')
    return names


def rotate(vertices, axis, origin, degrees):
    """Rotation about a line parallel to the given coordinate axis (0 = x, 1 = y)."""
    a = np.radians(degrees)
    i, j = [(1, 2), (2, 0), (0, 1)][axis]
    out = np.array(vertices, float)
    u, v = out[:, i] - origin[i], out[:, j] - origin[j]
    out[:, i] = origin[i] + u * np.cos(a) - v * np.sin(a)
    out[:, j] = origin[j] + u * np.sin(a) + v * np.cos(a)
    return out


def bounds(parts, pattern):
    v = np.vstack([v for n, v, _, _ in parts if re.match(pattern, n)])
    return v.min(0), v.max(0)


def without(parts, pattern):
    return [p for p in parts if not re.match(pattern, p[0])]


ARM = r'^(Arm|Unterarm|Oberarm|STS|Greifer|Handgelenk|Hand)'
COVERS = r'^(Haube|Akkuklappe|Distanz)'


def lift_pose(parts, moving, t):
    """Lift at t = 0 (bottom) to 1 (top): the levers turn, the rails follow the pins."""
    horn = r'^Metallhorn fuer Servo(_1)?$'
    lo, hi = bounds(parts, r'^Metallhorn fuer Servo$')
    axis = (lo + hi) / 2
    pin_lo, pin_hi = bounds(parts, r'^Zapfen M4 mit Kugellager 624$')
    pin = (pin_lo + pin_hi) / 2 - axis
    radius, top_angle = np.hypot(pin[1], pin[2]), np.arctan2(pin[1], pin[2])
    angle = top_angle + (1 - t) * np.radians(LEVER_SWEEP)
    offset = radius * (np.cos(angle) - np.cos(top_angle))
    out = []
    for name, v, f, c in parts:
        if re.match(horn + r'|^(Exzenter|Zapfen)', name):
            v = rotate(v, 0, [0, axis[1], axis[2]], -(1 - t) * LEVER_SWEEP)
        elif name in moving:
            v = v + [0, 0, offset]
        out.append((name, v, f, c))
    return out


def latch_pose(parts, opened):
    """Latches closed at opened = 0, fully open at 1."""
    out = []
    for name, v, f, c in parts:
        if name.startswith('Riegel'):
            side = 1 if v[:, 0].mean() > 0 else -1
            horns = [p for p in parts if p[0].startswith('Metallhorn') and p[1][:, 1].mean() < -60
                     and p[1][:, 0].mean() * side > 0]
            origin = (horns[0][1].min(0) + horns[0][1].max(0)) / 2
            v = rotate(v, 1, origin, side * LATCH_SWEEP * opened)
        out.append((name, v, f, c))
    return out


def ghost(parts, pattern, view, size, opacity=0.3):
    """View with the matching parts see-through; levers and pins in signal colours."""
    parts = [(n, v, f, np.array([0.95, 0.55, 0.1]) if n.startswith('Exzenter')
              else np.array([0.85, 0.15, 0.1]) if n.startswith('Zapfen') else c) for n, v, f, c in parts]
    solid = Scene(parts).render(*view, size)
    opened = Scene(without(parts, pattern)).render(*view, size)
    return Image.blend(opened, solid, opacity)


def ease(n):
    return (1 - np.cos(np.linspace(0, np.pi, n))) / 2


def labelled(scene, parts, azimuth, elevation, labels, size=(1400, 1000), picture=None):
    """Picture with numbered markers on the named parts and a legend underneath."""
    a, e = np.radians(azimuth), np.radians(elevation)
    back = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)])
    right = np.array([np.cos(a), np.sin(a), 0])
    up = np.cross(back, right)
    centre, span = fit(scene, azimuth, elevation, size)
    picture = picture or scene.render(azimuth, elevation, centre, span, size)
    rows = (len(labels) + 2) // 3
    image = Image.new('RGB', (size[0], size[1] + rows * 44 + 20), (250, 250, 250))
    image.paste(picture, (0, 0))
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=24)
    for number, (text, pattern, *shift) in enumerate(labels, 1):
        if not any(re.match(pattern, p[0]) for p in parts):
            continue
        lo, hi = bounds(parts, pattern)
        d = (lo + hi) / 2 + (shift[0] if shift else 0) - centre
        x = size[0] * (0.5 + d @ right / span)
        y = size[1] * 0.5 - d @ up / span * size[0]
        cx, cy = 40 + (number - 1) // rows * size[0] // 3, size[1] + 24 + (number - 1) % rows * 44
        for px, py in ((x, y), (cx, cy)):
            draw.ellipse([px - 17, py - 17, px + 17, py + 17], fill=(255, 255, 255), outline=(20, 20, 20), width=3)
            draw.text((px, py), str(number), fill=(20, 20, 20), font=font, anchor='mm')
        draw.text((cx + 30, cy), text, fill=(20, 20, 20), font=font, anchor='lm')
    return image


def details(parts):
    boards = [('Raspberry Pi 5', r'^Raspberry Pi', 0), ('Raspberry Pi adapter board', r'^Adapter HAT', 45),
              ('Motor controllers', r'^Motorplatine', 90), ('Power management board', r'^Power-Management', 135),
              ('DCDC shield', r'^Zusatzversorgung', 180)]
    base = [p for p in parts if re.match(r'^(Bodenblech|Raspberry|Adapter HAT|Motorplatine|Power-Management|Zusatz|Akku |Akkubank|'
                                         r'Kippschalter|Not-Aus|Getriebemotor|Motorhalter|Mecanum|Standard-Servo)', p[0])]
    exploded = []
    for name, v, f, c in base:
        lift = next((z for _, pattern, z in boards if re.match(pattern, name)), 0)
        lift += 60 if re.match(r'^Akku ', name) else 0
        exploded.append((name, v + [0, 0, lift], f, c))
    labelled(Scene(exploded), exploded, 215, 38, [(text, pattern) for text, pattern, _ in boards] + [
        ('Battery', r'^Akku '), ('Battery tray', r'^Akkubank'), ('Emergency stop', r'^Not-Aus'),
        ('Toggle switch', r'^Kippschalter'), ('Drive motor', r'^Getriebemotor.*Encoder$'),
        ('Latch servo', r'^Standard-Servo 40 x 20_2'), ('Lift servo', r'^Standard-Servo 40 x 20_1')],
    ).save(OUT / 'electronics.png')

    side = r'^(Hubleiste|Hubservohalter|Exzenter|Zapfen|Zunge|Zungengummi|Rollenarm|Rolle:|Standard-Servo|Metallhorn|MakerBeam)'
    half = [p for p in parts if re.match(side, p[0]) and p[1][:, 0].min() > 90 and p[1][:, 0].max() < 162
            and p[1][:, 1].min() > -90 and p[1][:, 1].max() < 100 and p[1][:, 2].max() < 150]
    labelled(Scene(half), half, 258, 14, [
        ('Lift rail', r'^Hubleiste', (0, -14, -40)), ('Lift servo', r'^Standard-Servo', (0, 0, 22)),
        ('Lever', r'^Exzenter', (0, 0, -12)),
        ('Pin with ball bearing', r'^Zapfen'), ('Tongue', r'^Zunge$', (0, 30, 0)), ('Guide rollers', r'^Rolle: Kugellager 624, M4 x 20$')],
        picture=ghost(half, r'^Hubleiste', (258, 14, *fit(Scene(half), 258, 14, (1400, 1000))), (1400, 1000)),
    ).save(OUT / 'lift-parts.png')

    moving = lifted(half)
    view = fit(Scene(half), 258, 14, (640, 640))
    frames = [ghost(lift_pose(half, moving, t), r'^Hubleiste', (258, 14, *view), (640, 640)) for t in ease(24)]
    gif(frames + frames[::-1], OUT / 'lift-mechanism.gif', [700] + [60] * 22 + [900] + [60] * 22 + [700, 60])

    front = without(parts, ARM)
    view = fit(Scene(latch_pose(front, 1)), 0, 12, (800, 520))
    frames = [Scene(latch_pose(front, 1 - t)).render(0, 12, *view, (800, 520)) for t in ease(20)]
    gif(frames + frames[::-1], OUT / 'latches.gif', [900] + [60] * 18 + [1200] + [60] * 18 + [900, 60])
    Scene(front).render(30, 35, *fit(Scene(front), 30, 35, (1200, 900)), (1200, 900)).save(OUT / 'box-locked.png')


class Scene:
    def __init__(self, parts, moved=frozenset(), offset=0.0):
        vertices, faces, colours, ids, count = [], [], [], [], 0
        for i, (name, v, f, c) in enumerate(parts):
            if name in moved:
                v = v + [0, 0, offset]
            vertices.append(v)
            faces.append(f + count)
            colours.append(np.tile(c, (len(f), 1)))
            ids.append(np.full(len(f), i))
            count += len(v)
        v = np.vstack(vertices).astype(np.float32)
        f = np.vstack(faces).astype(np.int32)
        self.scene = rtcore_scene.EmbreeScene()
        TriangleMesh(self.scene, v, f)
        tri = v[f].astype(float)
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        self.normals = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        self.colours, self.ids = np.vstack(colours), np.concatenate(ids)
        self.lo, self.hi = v.min(0), v.max(0)

    def render(self, azimuth, elevation, centre, span, size, ss=2):
        """Orthographic view; azimuth 0 looks from the front, span is the visible width in mm."""
        a, e = np.radians(azimuth), np.radians(elevation)
        back = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)])
        right = np.array([np.cos(a), np.sin(a), 0])
        up = np.cross(back, right)
        w, h = size[0] * ss, size[1] * ss
        x = (np.arange(w) + 0.5) / w - 0.5
        y = 0.5 - (np.arange(h) + 0.5) / h
        gx, gy = np.meshgrid(x * span, y * span * h / w)
        origins = centre + back * 2000 + gx[..., None] * right + gy[..., None] * up
        directions = np.broadcast_to(-back, origins.shape)
        hit = self.scene.run(origins.reshape(-1, 3).astype(np.float32),
                             directions.reshape(-1, 3).astype(np.float32), output=1)
        prim, depth = hit['primID'].reshape(h, w), hit['tfar'].reshape(h, w)
        mask = prim >= 0
        image = np.tile(BACKGROUND, (h, w, 1))
        n = self.normals[prim[mask]]
        n = np.where((n @ back)[:, None] < 0, -n, n)
        key = back + 0.6 * up - 0.5 * right
        key /= np.linalg.norm(key)
        light = 0.45 + 0.4 * np.clip(n @ key, 0, 1) + 0.2 * np.clip(n @ back, 0, 1)
        image[mask] = np.clip(self.colours[prim[mask]] * light[:, None] + 0.03, 0, 1)
        part = np.where(mask, self.ids[np.maximum(prim, 0)], -1)
        depth = np.where(mask, depth, 1e4)
        edge = np.zeros((h, w), bool)
        for axis in (0, 1):
            edge |= (part != np.roll(part, 1, axis)) | (np.abs(depth - np.roll(depth, 1, axis)) > 6)
        image[edge & mask] *= 0.55
        return Image.fromarray((image * 255).astype(np.uint8)).resize(size, Image.LANCZOS)


def fit(scene, azimuth, elevation, size, margin=1.06):
    a, e = np.radians(azimuth), np.radians(elevation)
    back = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)])
    right = np.array([np.cos(a), np.sin(a), 0])
    up = np.cross(back, right)
    corners = np.array([[x, y, z] for x in (scene.lo[0], scene.hi[0])
                        for y in (scene.lo[1], scene.hi[1]) for z in (scene.lo[2], scene.hi[2])])
    centre = (scene.lo + scene.hi) / 2
    d = corners - centre
    span = 2 * max(np.abs(d @ right).max(), np.abs(d @ up).max() * size[0] / size[1])
    return centre, span * margin


def gif(frames, path, duration):
    palette = frames[0].quantize(colors=128, method=Image.Quantize.MEDIANCUT)
    quantized = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    quantized[0].save(path, save_all=True, append_images=quantized[1:], duration=duration, loop=0)


STEPS = [  # one picture per step of docs/build; the first matching step takes a part
    ('side-modules', r'^(MakerBeam|L-Winkel)', lambda x, y, z: abs(x) > 100),
    ('bridge', r'^(MakerBeam|L-Winkel|Rueckwand)', None),
    ('drive', r'^(Motorhalter|Getriebemotor|Motorgummi|Mecanum)', None),
    ('lift', r'^(Hubservohalter|Exzenter|Zapfen|Rollenarm|Rolle:|Hubleiste|Zunge)', None),
    ('lift', r'^(Standard-Servo|Metallhorn)', lambda x, y, z: y > -40),
    ('latches', r'^(Einfuehrnase|Servohalter Riegel|Riegel|Standard-Servo|Metallhorn)', None),
    ('electronics', r'^(Bodenblech|Raspberry|Adapter HAT|Motorplatine|Power-Management|Zusatz|Akkubank|Akku )', None),
    ('hood', r'^(Haube|Distanz|Rippe|Akkuklappe)', None),
    ('top', r'^(RPLIDAR|Unterlegplatte|Not-Aus|Kippschalter|Arm|Unterarm|Oberarm|STS|Greifer|Handgelenk|Hand)', None),
]


def assembly(parts):
    """Cumulative pictures of the assembly; new parts in colour, earlier ones pale."""
    step_of = {}
    for name, v, _, _ in parts:
        x, y, z = (v.min(0) + v.max(0)) / 2
        for step, pattern, where in STEPS:
            if re.match(pattern, name) and (where is None or where(x, y, z)):
                step_of[name] = step
                break
    missing = [p[0] for p in parts if p[0] not in step_of and not p[0].startswith('Referenzbox')]
    if missing:
        print('Parts without an assembly step, shown in the last one:', missing)
        step_of.update(dict.fromkeys(missing, STEPS[-1][0]))
    order = list(dict.fromkeys(step for step, _, _ in STEPS))
    everything = Scene([p for p in parts if p[0] in step_of])
    view = fit(everything, 35, 35, (1200, 900))
    low = fit(Scene(without([p for p in parts if p[0] in step_of], ARM)), 35, 35, (1200, 900))
    for number, step in enumerate(order, 1):
        shown = [(n, v, f, c if step_of[n] == step else 0.55 * c.mean() + 0.45 + 0 * c) for n, v, f, c in parts
                 if n in step_of and order.index(step_of[n]) < number]
        Scene(shown).render(35, 35, *(view if step == order[-1] else low), (1200, 900)).save(OUT / f'step-{number}.png')


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    OUT.mkdir(parents=True, exist_ok=True)
    parts = load(sys.argv[1])
    robot = Scene(parts)
    for name, azimuth, elevation in [('robot', 35, 28), ('underside', 35, -28), ('top', 0, 90), ('side', 90, 0),
                                     ('front', 0, 0)]:
        size = (1200, 1000)
        robot.render(azimuth, elevation, *fit(robot, azimuth, elevation, size), size).save(OUT / f'{name}.png')

    size = (640, 540)
    radius = np.linalg.norm((robot.hi - robot.lo)[:2])
    centre = (robot.lo + robot.hi) / 2
    # the turning footprint also needs room above and below
    low = centre - [0, 0, radius * 0.04]
    gif([robot.render(a, 25, low, radius * 1.34, size) for a in range(0, 360, 6)], OUT / 'turntable.gif', 80)

    # the arm would hide the lift
    base = [p for p in parts if not re.match(r'^(Arm|Unterarm|Oberarm|STS|Greifer|Handgelenk|Hand)', p[0])]
    moving = lifted(base)
    top = Scene(base)
    view = fit(top, 30, 22, size)
    heights = (1 - np.cos(np.linspace(0, np.pi, 16))) / 2
    frames = [Scene(base, moving, (h - 1) * STROKE).render(30, 22, *view, size) for h in heights]
    gif(frames + frames[::-1], OUT / 'lift.gif', [600] + [60] * 14 + [900] + [60] * 14 + [600, 60])

    details(parts)
    assembly(parts)


if __name__ == '__main__':
    main()
