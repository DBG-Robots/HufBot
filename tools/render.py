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
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / 'docs' / 'bilder'
BACKGROUND = np.array([0.98, 0.98, 0.98])
STROKE = 24.0
# parts that move with the lift; rollers only if they sit on a roller arm
LIFTED = r'^(Hubleiste|Zunge|Zungengummi|Rollenarm|Referenzbox)'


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
    gif([robot.render(a, 25, centre, radius * 1.05, size) for a in range(0, 360, 6)], OUT / 'turntable.gif', 80)

    # the arm would hide the lift
    base = [p for p in parts if not re.match(r'^(Arm|Unterarm|Oberarm|STS|Greifer|Handgelenk|Hand)', p[0])]
    moving = lifted(base)
    top = Scene(base)
    view = fit(top, 30, 22, size)
    heights = (1 - np.cos(np.linspace(0, np.pi, 16))) / 2
    frames = [Scene(base, moving, (h - 1) * STROKE).render(30, 22, *view, size) for h in heights]
    gif(frames + frames[::-1], OUT / 'lift.gif', [600] + [60] * 14 + [900] + [60] * 14 + [600, 60])


if __name__ == '__main__':
    main()
