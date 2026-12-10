"""Render a model-derived site plate using its cached Rhino meshes."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import rhino3dm as rhino
from PIL import Image, ImageDraw

SIZE = 1400
BOUNDS = (-315, -1525, 315, -895)
COLORS = {"场地": (231, 222, 204), "water": (103, 152, 154),
          "绿化": (113, 138, 93), "建筑": (170, 87, 65)}


def meshes(geometry):
    if isinstance(geometry, rhino.Mesh):
        yield geometry
    elif isinstance(geometry, rhino.Brep):
        for face in geometry.Faces:
            mesh = face.GetMesh(rhino.MeshType.Render)
            if mesh:
                yield mesh
    elif isinstance(geometry, rhino.Extrusion):
        mesh = geometry.GetMesh(rhino.MeshType.Render)
        if mesh:
            yield mesh


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("mode", choices=["context", "open"])
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if not args.model.is_file() or args.model.suffix.lower() != ".3dm":
        parser.error("需要現存的 .3dm 輸入模型")
    if args.output.exists() or args.output.suffix.lower() != ".png":
        parser.error("需要一個尚不存在的 .png 輸出路徑")
    model = rhino.File3dm.Read(str(args.model))
    if model is None or model.Settings.ModelUnitSystem != rhino.UnitSystem.Meters:
        parser.error("需要可讀的米制 Rhino 模型")
    layers = {layer.Index: layer.Name for layer in model.Layers}
    if not COLORS.keys() <= set(layers.values()):
        parser.error("缺少 V7 場地圖層")
    left, bottom, right, top = BOUNDS
    scale = (SIZE - 48) / (top - bottom)
    faces = {name: [] for name in COLORS}
    missing = {name: 0 for name in COLORS}
    for obj in model.Objects:
        name = layers.get(obj.Attributes.LayerIndex)
        if name not in COLORS or (name == "建筑" and args.mode == "open"):
            continue
        geometry = obj.Geometry
        if not isinstance(geometry, (rhino.Brep, rhino.Extrusion, rhino.Mesh)):
            continue
        box = geometry.GetBoundingBox()
        if box.Max.X < left or box.Min.X > right or box.Max.Y < bottom or box.Min.Y > top:
            continue
        cached = list(meshes(geometry))
        if not cached:
            missing[name] += 1
        for mesh in cached:
            for a, b, c, d in mesh.Faces:
                vertices = [mesh.Vertices[i] for i in ((a, b, c) if c == d else (a, b, c, d))]
                if (max(v.X for v in vertices) < left or min(v.X for v in vertices) > right
                        or max(v.Y for v in vertices) < bottom or min(v.Y for v in vertices) > top):
                    continue
                points = [(round(SIZE / 2 + v.X * scale), round(SIZE / 2 - (v.Y - (bottom + top) / 2) * scale)) for v in vertices]
                area = sum(x1*y2-x2*y1 for (x1,y1),(x2,y2) in zip(points, points[1:]+points[:1]))
                if not area:
                    continue
                elevation = sum(v.Z for v in vertices) / len(vertices)
                faces[name].append((elevation, points))
    required = COLORS.keys() if args.mode == "context" else COLORS.keys() - {"建筑"}
    if not all(faces[name] for name in required):
        parser.error("研究窗內缺少可繪製圖層：" + ", ".join(sorted(name for name in required if not faces[name])))
    image = Image.new("RGB", (SIZE, SIZE), "#f3eee4")
    draw = ImageDraw.Draw(image)
    for coordinate in range(-300, 301, 100):
        offset = round(SIZE / 2 + coordinate * scale)
        draw.line((offset, 24, offset, SIZE-24), fill="#d8d0c4")
        draw.line((24, offset, SIZE-24, offset), fill="#d8d0c4")
    for name in COLORS:
        for elevation, points in sorted(faces[name], key=lambda face: face[0]):
            shade = min(1.16, 1 + math.log1p(max(0, elevation)) / 25) if name == "建筑" else 1
            color = tuple(min(255, round(channel * shade)) for channel in COLORS[name])
            draw.polygon(points, fill=color)
    image.paste("#f3eee4", (0, 0, SIZE, 24))
    image.paste("#f3eee4", (0, SIZE-23, SIZE, SIZE))
    image.paste("#f3eee4", (0, 0, 24, SIZE))
    image.paste("#f3eee4", (SIZE-23, 0, SIZE, SIZE))
    y = SIZE - 34
    draw.line((36, y, 36 + round(100 * scale), y), fill="#272b29", width=3)
    draw.text((36, y-17), "100 m", fill="#272b29")
    draw.rectangle((24, 24, SIZE-24, SIZE-24), outline="#a79e90")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as stream:
        image.save(stream, format="PNG")
    with Image.open(args.output) as checked:
        checked.verify()
    print(json.dumps({"mode": args.mode, "model": str(args.model), "model_sha256": sha(args.model),
                      "output": str(args.output), "output_sha256": sha(args.output),
                      "size": image.size, "window_m": BOUNDS,
                      "faces": {name: len(items) for name, items in faces.items()},
                      "objects_without_cache": missing}, ensure_ascii=False))


if __name__ == "__main__":
    main()
