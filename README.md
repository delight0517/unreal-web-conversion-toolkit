# Unreal web conversion tools

The new manifest converter, inventory and media export scripts and their tests
are available under MIT in LICENSE-toolkit.txt. This license does not cover
Unreal Engine, game assets, textures, audio, characters or third-party code.
Check rights before sharing exported assets.

## Inventory

Run inventory_unreal.py with Unreal Editor's -ExecutePythonScript option and
UNREAL_INVENTORY_FILE set to a new absolute JSON file. Enable the Python plugin.
The inventory lists package paths and asset classes. Select only assets you own
and write a JSON array of inventory entries to UNREAL_MEDIA_LIST.

## Media

Run export_media.py in Unreal with UNREAL_MEDIA_DIR set to a fresh directory.
The exporter requests WAV and GLB for SoundWave, SkeletalMesh and AnimSequence through installed Unreal exporters and writes
media-report.json with per-asset status and hashes. Exporter availability depends
on engine plugins. Inspect failures and verify skeletons, skin weights and clips
in a glTF viewer. Animation blueprints and sound cues require manual translation.

## Materials and portable metadata

Create a JSON manifest with an assets array. Each entry has type, file and
optional source, inputs or animations fields. Supported material input names
are BaseColor, Normal, Roughness, Metallic, AmbientOcclusion and Emissive.
Run python web_manifest.py input.json output.json. Paths are relative to the input.
The output records hashes and channel names. Arbitrary shader graphs require
manual review. This tool does not compile Unreal shaders.

Run python -B -m unittest discover -s scripts/unreal-web -p test_web_manifest.py
from the repository root. Exported content remains local unless separately
approved for distribution.

## Level and material sections

Run export_level.py in Unreal Editor with UNREAL_LEVEL set to the package path
and UNREAL_LEVEL_DIR set to a fresh output directory. UNREAL_SKIP_MESHES may
contain a JSON array of mesh object paths to exclude. Some invalid meshes can
crash the OBJ exporter, so inspect source assets before exporting.

Run export_sections.py with UNREAL_SCENE_JSON pointing to the resulting
scene.json and UNREAL_SECTION_DIR pointing to a fresh directory. It exports
multi-material meshes as GLB and records hashes. Match material slots to your
renderer using the original instance material list. The OBJ exporter can omit
face material assignments and normal indices. Review results in a glTF viewer.

The PBR helper accepts explicit texture references prefixed with texture: and
scalar roughness and metallic values. It covers common PBR channels. Custom
Unreal shader graphs, Blueprint behavior and animation blueprints require
manual interpretation and validation.


## Scene validation

Run python audit_scene.py scene.json or pass a gzip-compressed JSON file.
The audit checks source identity, mesh indices, material ranges, references and transforms.
It exits with a nonzero status for errors. Declared missing geometry is reported as a warning.
Run python -B -m unittest test_audit_scene to verify the synthetic regression fixtures.
This audit does not establish visual equivalence or translate Blueprint and shader graphs.
