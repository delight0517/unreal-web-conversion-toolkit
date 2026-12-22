"""Convert a declared Unreal asset export manifest into a portable web manifest."""
import argparse
import hashlib
import json
from pathlib import Path

CHANNELS = {"BaseColor": "baseColor", "Normal": "normal", "Roughness": "roughness",
            "Metallic": "metallic", "AmbientOcclusion": "occlusion", "Emissive": "emissive"}
AUDIO = {".wav", ".ogg", ".mp3", ".flac", ".opus"}

def convert(manifest, root):
    result = {"schema": 1, "assets": [], "warnings": []}
    root = root.resolve()
    for asset in manifest["assets"]:
        path = (root / asset["file"]).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError("Missing or unsafe file: " + asset["file"])
        kind = asset["type"]
        if kind == "audio" and path.suffix.lower() not in AUDIO:
            raise ValueError("Unsupported audio format: " + path.suffix)
        if kind == "character" and path.suffix.lower() not in {".gltf", ".glb"}:
            raise ValueError("Character requires a glTF export")
        entry = dict(asset)
        entry["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        if kind == "material":
            entry["channels"] = {}
            for source, target in CHANNELS.items():
                if source in asset.get("inputs", {}):
                    entry["channels"][target] = asset["inputs"][source]
            result["warnings"].append("Material graph requires manual review: " + asset["file"])
        if kind == "character" and not asset.get("animations"):
            result["warnings"].append("No animation clips declared: " + asset["file"])
        result["assets"].append(entry)
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = convert(json.loads(args.manifest.read_text(encoding="utf-8")), args.manifest.parent)
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(data, out, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    main()
