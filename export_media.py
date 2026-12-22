"""Export selected SoundWave and SkeletalMesh assets using installed Unreal exporters."""
import os
import json
import hashlib
from pathlib import Path
import unreal

root = Path(os.environ["UNREAL_MEDIA_DIR"])
root.mkdir(parents=True, exist_ok=True)
paths = json.loads(Path(os.environ["UNREAL_MEDIA_LIST"]).read_text(encoding="utf-8"))
records = []
for item in paths:
    kind = item["class"]
    if kind not in {"SoundWave", "SkeletalMesh", "AnimSequence"}:
        continue
    suffix = ".wav" if kind == "SoundWave" else ".glb"
    name = hashlib.sha256(item["path"].encode()).hexdigest()[:20] + suffix
    target = root / name
    record = {"source": item["path"], "class": kind, "file": name}
    try:
        if target.exists():
            raise RuntimeError("Output already exists")
        task = unreal.AssetExportTask()
        task.object = unreal.load_asset(item["path"])
        task.filename = str(target)
        task.automated = True
        task.replace_identical = False
        if not task.object or not unreal.Exporter.run_asset_export_task(task):
            raise RuntimeError("No successful exporter for this asset")
        if not target.is_file() or not target.stat().st_size:
            raise RuntimeError("Exporter produced no file")
        record["sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
        record["status"] = "exported"
    except Exception as exc:
        record["status"] = "failed"
        record["error"] = str(exc)
    records.append(record)
with (root / "media-report.json").open("x", encoding="utf-8") as stream:
    json.dump(records, stream, indent=2, ensure_ascii=False)
unreal.log("UNREAL_MEDIA_COMPLETE")
