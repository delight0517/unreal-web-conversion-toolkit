"""Export the original Unreal level without saving or modifying source assets."""
import os, json, hashlib
import unreal

level = os.environ["UNREAL_LEVEL"]
skipped = set(json.loads(os.environ.get("UNREAL_SKIP_MESHES", "[]")))
out = os.environ["UNREAL_LEVEL_DIR"]
os.makedirs(out, exist_ok=True)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(level)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
meshes, instances, lights = {}, [], []
def vec(v):
    return [v.x, v.y, v.z]
for actor in actors:
    for comp in actor.get_components_by_class(unreal.StaticMeshComponent):
        mesh = comp.get_editor_property("static_mesh")
        if not mesh:
            continue
        path = mesh.get_path_name()
        if path not in meshes:
            filename = hashlib.sha256(path.encode()).hexdigest()[:20] + ".obj"
            target = os.path.join(out, filename)
            if path in skipped:
                meshes[path] = None  # Explicitly excluded by the caller
            elif not os.path.isfile(target) or os.path.getsize(target) < 100:
                unreal.log("LEVEL_MESH " + path)
                task = unreal.AssetExportTask()
                task.object = mesh
                task.filename = target
                task.automated = True
                task.replace_identical = True
                task.exporter = unreal.StaticMeshExporterOBJ()
                if not unreal.Exporter.run_asset_export_task(task):
                    raise RuntimeError("Mesh export failed: " + path)
            if path not in meshes:
                meshes[path] = filename
        q = unreal.MathLibrary.conv_rotator_to_quaternion(comp.get_world_rotation())
        instances.append(dict(label=actor.get_actor_label(), mesh=path,
            location=vec(comp.get_world_location()), rotation=[q.x,q.y,q.z,q.w], scale=vec(comp.get_world_scale()),
            materials=[m.get_name() if m else "" for m in comp.get_materials()]))
    for comp in actor.get_components_by_class(unreal.LightComponent):
        color = comp.get_editor_property("light_color")
        direction = comp.get_forward_vector()
        kind = ("spot" if isinstance(comp, unreal.SpotLightComponent) else
                "directional" if isinstance(comp, unreal.DirectionalLightComponent) else
                "point" if isinstance(comp, unreal.PointLightComponent) else "other")
        record = dict(label=actor.get_actor_label(), location=vec(comp.get_world_location()),
            intensity=comp.get_editor_property("intensity"), kind=kind,
            color=[color.r, color.g, color.b], direction=vec(direction))
        if kind in ("point", "spot"):
            record["radius"] = comp.get_editor_property("attenuation_radius")
        if kind == "spot":
            record["inner"] = comp.get_editor_property("inner_cone_angle")
            record["outer"] = comp.get_editor_property("outer_cone_angle")
        lights.append(record)
with open(os.path.join(out, "scene.json"), "w", encoding="utf-8") as f:
    json.dump(dict(source=level, meshes=meshes,
                   instances=instances, lights=lights), f, ensure_ascii=False)
unreal.log("LEVEL_EXPORT_COMPLETE")
