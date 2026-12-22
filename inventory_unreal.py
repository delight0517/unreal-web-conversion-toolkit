"""Run with Unreal Editor Python. Inventory assets without saving the project."""
import json
import os
import unreal

registry = unreal.AssetRegistryHelpers.get_asset_registry()
registry.search_all_assets(True)
assets = registry.get_assets_by_path("/Game", recursive=True)
records = []
for asset in assets:
    cls = str(asset.asset_class_path.asset_name)
    if cls not in {"SoundWave", "SoundCue", "Material", "MaterialInstanceConstant",
                   "SkeletalMesh", "Skeleton", "AnimSequence", "AnimBlueprint",
                   "BlendSpace", "Blueprint", "Texture2D"}:
        continue
    records.append({"path": str(asset.package_name), "class": cls})
output = os.environ["UNREAL_INVENTORY_FILE"]
with open(output, "x", encoding="utf-8") as stream:
    json.dump(sorted(records, key=lambda r: r["path"]), stream, indent=2)
unreal.log("UNREAL_INVENTORY_COMPLETE")
