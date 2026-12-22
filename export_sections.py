"""Export multi-material static meshes as glTF to preserve material sections."""
import os
import json
import hashlib
from pathlib import Path
import unreal

source = json.loads(Path(os.environ["UNREAL_SCENE_JSON"]).read_text(encoding="utf-8"))
root = Path(os.environ["UNREAL_SECTION_DIR"])
root.mkdir(parents=True, exist_ok=True)
report = {}
for path in sorted({i["mesh"] for i in source["instances"] if len(i["materials"]) > 1}):
    name = hashlib.sha256(path.encode()).hexdigest()[:20] + ".glb"
    target = root / name
    entry = {"file": name}
    try:
        if target.exists():
            raise RuntimeError("Output already exists")
        task = unreal.AssetExportTask()
        task.object = unreal.load_asset(path)
        task.filename = str(target)
        task.automated = True
        if not task.object or not unreal.Exporter.run_asset_export_task(task):
            raise RuntimeError("No successful glTF exporter")
        if not target.is_file() or not target.stat().st_size:
            raise RuntimeError("Empty output")
        entry["sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
        entry["status"] = "exported"
    except Exception as exc:
        entry["status"] = "failed"
        entry["error"] = str(exc)
    report[path] = entry
with (root / "report.json").open("x", encoding="utf-8") as stream:
    json.dump(report, stream, indent=2)
unreal.log("UNREAL_SECTIONS_COMPLETE")
