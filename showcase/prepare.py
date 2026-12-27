"""Recreate the illustration from the same positioned meshes as the fit check."""
import json
from pathlib import Path
import sys
import trimesh

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from catalogue import records
from working_fit import fitted

def main(**kwargs):
    kwargs.setdefault("part","project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_t4066_integrated_bay_extra")
    folder, record = next((p,r) for p,r in records(part_filter=kwargs["part"]) if p.name==kwargs["part"])
    scene = fitted(folder,record["oobb_details"])
    cache = root/"build"/"showcase"
    cache.mkdir(parents=True,exist_ok=True)
    if isinstance(scene,tuple):
        scene, positions = scene
        (cache/"mounts.json").write_text(json.dumps(positions))
    for key,obj in scene.items():
        if isinstance(obj,list):
            file,colour,point,angles = obj
            obj = trimesh.load_mesh(file)
            from math import radians
            obj.apply_transform(trimesh.transformations.euler_matrix(*(radians(v) for v in angles)))
            obj.apply_translation(point)
        obj.export(cache/(key+".stl"))

if __name__=="__main__":
    main()
