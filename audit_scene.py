"""Audit a packed Unreal scene before publishing. Supports JSON and gzip JSON."""
import argparse
import gzip
import json
import math
from pathlib import Path


def audit(scene):
    errors = []
    warnings = []
    if not scene.get("source") or not scene.get("sourceSha256"):
        errors.append("Missing source identity or hash")
    meshes = scene.get("meshes", {})
    materials = scene.get("materials", {})
    missing = set(scene.get("missing", []))
    for name, mesh in meshes.items():
        if mesh is None:
            if name not in missing:
                errors.append("Undeclared missing mesh: " + name)
            else:
                warnings.append("Missing source geometry: " + name)
            continue
        p, uv, indices = mesh.get("p", []), mesh.get("uv", []), mesh.get("i", [])
        if len(p) < 9 or len(p) % 3 or len(uv) != len(p) // 3 * 2:
            errors.append("Invalid vertex attributes: " + name)
        if not indices or len(indices) % 3 or any(
            type(i) is not int or i < 0 or i >= len(p) // 3 for i in indices
        ):
            errors.append("Invalid indices: " + name)
        for group in mesh.get("groups", []):
            start, count = group.get("start", -1), group.get("count", -1)
            if start < 0 or count <= 0 or start + count > len(indices) or start % 3 or count % 3:
                errors.append("Invalid material range: " + name)
    for instance in scene.get("instances", []):
        name = instance.get("mesh")
        if name not in meshes:
            errors.append("Unknown mesh: " + str(name))
        for key, size in (("location", 3), ("rotation", 4), ("scale", 3)):
            value = instance.get(key, [])
            if len(value) != size or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in value):
                errors.append("Invalid transform: " + str(name) + " " + key)
        for material in instance.get("materials", []):
            if material and material not in materials:
                errors.append("Unknown material: " + material)
    return {"errors": sorted(set(errors)), "warnings": sorted(set(warnings)),
            "instances": len(scene.get("instances", [])), "meshes": len(meshes)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scene", type=Path)
    args = parser.parse_args()
    raw = args.scene.read_bytes()
    if raw.startswith(b"\x1f\x8b"):
        raw = gzip.decompress(raw)
    result = audit(json.loads(raw))
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(result["errors"]))


if __name__ == "__main__":
    main()
