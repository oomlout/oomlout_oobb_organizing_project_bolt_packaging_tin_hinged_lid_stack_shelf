"""Create individual editable plates, two-plate bays and a seven-plate collection."""
from concurrent.futures import ThreadPoolExecutor
import sys
import trimesh
from catalogue import config, records, ROOT
from working_populate import KITS,locations,title
sys.path.insert(0,str(ROOT/"components/print_profiles"))
from print_projects import publish_print_projects,slice_print_projects
from project_summary import SummaryPlate


def layout(d):
    result = []
    for n in range(1,3 if d["kind"] in KITS else 2):
        objects = []
        for spec in d["printed_pieces"]:
            if spec["plate"]!=n:
                continue
            for i in range(spec["quantity"]):
                xy = (0,0)
                label = spec["name"]
                if spec["role"]=="spacer":
                    xy = locations()[i] if d["kind"]=="spacer" else (99,19*(i-5))
                    label += f" {i+1:02d}"
                objects.append(dict(spec,name=label,xy=xy))
        name = title(d)
        if d["kind"] in KITS:
            name += " / lower" if n==1 else " / top"
        result.append((name,objects))
    return result


def main(**kwargs):
    kwargs.setdefault("filter","")
    kwargs.setdefault("slice_profiles",False)
    kwargs.setdefault("workers",2)
    plates = []
    for folder,p in records(ROOT,kwargs["filter"]):
        d = p["oobb_details"]
        for name,objects in layout(d):
            pieces,paths,slots = [],[],[]
            for spec in objects:
                file = folder/(spec["source"]+".stl")
                mesh = trimesh.load_mesh(file)
                if not mesh.is_volume or mesh.body_count!=1 or abs(mesh.bounds[0,2])>.0001:
                    raise ValueError(file)
                mesh.apply_translation([*spec["xy"],0])
                pieces.append((spec["name"],mesh))
                paths.append(file.relative_to(ROOT).as_posix())
                slots.append(spec["slot"])
            note = "Print both plates once per bay." if d["kind"] in KITS else "Replacement layout. Print flat."
            plates.append(SummaryPlate(part_id=folder.name,name=name,pieces=pieces,keep_layout=True,
                                       source_stls=paths,filaments=slots,notes=note))
    settings = config()
    indexes = publish_print_projects(plates=plates,template=ROOT/"source_file/print_profiles/default.3mf",
                                     repo_root=ROOT,title=settings["title"],description=settings["summary"],
                                     full_catalogue=not kwargs["filter"])
    if kwargs["slice_profiles"]:
        with ThreadPoolExecutor(max_workers=kwargs["workers"]) as pool:
            list(pool.map(lambda path:slice_print_projects([path]),indexes))


if __name__=="__main__":
    main()
