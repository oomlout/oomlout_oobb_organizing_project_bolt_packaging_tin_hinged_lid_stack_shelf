"""Render only changed assembly views in the shared OOBB Blender studio."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import copy
import hashlib
import json
import os
import shutil
import subprocess
from tempfile import TemporaryDirectory
from PIL import Image

from catalogue import ROOT,records
from working_fit import fitted
from working_populate import KITS

TOOLS = ROOT/"components/wire_assembly"
CACHE = ROOT/"build/rack"


def stage_for(folder):
    return CACHE/hashlib.sha256(folder.name.encode()).hexdigest()[:16]


def scene(folder,d):
    stage = stage_for(folder)
    raw = stage/"raw"
    raw.mkdir(parents=True,exist_ok=True)
    jobs = []

    def job(name,objects,eye=(-.75,1.6,1.25),size=710):
        jobs.append(dict(target=str(raw/(name+".png")),objects=objects,eye=list(eye),size=size))

    if d["kind"] not in KITS:
        obj = [[str(folder/"3dpr.stl"),"teal",[0,0,0],[0,0,0]]]
        job("bed",obj)
        job("face",obj,(0,0,1))
        if d["kind"]=="spacer":
            job("part_spacer",[[str(folder/"part_1/3dpr.stl"),"teal",[0,0,0],[0,0,0]]],size=420)
        return jobs

    meshes = fitted(folder,d)
    for key in ("bolt","nut","spacer"):
        if key in meshes:
            meshes["one_"+key] = list(meshes[key].split())[0]
    for key,mesh in meshes.items():
        mesh.export(stage/(key+".stl"))

    def obj(key,y=0,z=0):
        material = dict(nut="steel",bolt="fastener",tin="tin").get(key.removeprefix("one_"),"teal")
        return [str(stage/(key+".stl")),material,[0,y,z],[0,0,0]]

    for key in meshes:
        if not key.startswith("one_"):
            job("part_"+key,[obj("one_"+key if "one_"+key in meshes else key)],size=410)
    base = "shelf" if "shelf" in meshes else "base"
    lower = [obj(base),obj("bolt")]
    lift = [obj("spacer")] if "spacer" in meshes else []
    stack = lower+lift+[obj("cap")]
    closed = stack+[obj("nut")]
    final = closed+[obj("tin")]
    job("step_01",[obj(base,z=48),obj("bolt")],(-.7,1.6,.92))
    job("step_02",lower+([obj("spacer",z=42)] if lift else [])+[obj("cap",z=86 if lift else 45)])
    job("step_03",stack+[obj("nut",z=35)],(-.6,1.6,.9))
    job("step_04",closed+[obj("tin",y=120)],(-1.5,1.2,1.05))
    job("book_cover",final,(-.7,1.7,.78),940)
    job("winding",lower+lift,(0,0,1))
    job("routing",final,(0,1,.18))
    return jobs


def main(**kwargs):
    jobs = []
    for folder,p in records(ROOT,kwargs.get("filter","")):
        jobs.extend(scene(folder,p["oobb_details"]))
    exe = os.getenv("BLENDER_EXE") or shutil.which("blender")
    if not exe:
        raise FileNotFoundError("Set BLENDER_EXE or add Blender to PATH")
    cachefile = CACHE / "render_hashes.json"
    previous = json.loads(cachefile.read_bytes()) if cachefile.exists() else {}
    worker = hashlib.sha256((TOOLS / "render.py").read_bytes()).hexdigest()

    def sig(job):
        return hashlib.sha256(
            (
                worker
                + json.dumps(job, sort_keys=True)
                + "".join(
                    hashlib.sha256(Path(i[0]).read_bytes()).hexdigest()
                    for i in job["objects"]
                )
            ).encode()
        ).hexdigest()

    hashes = {job["target"]: sig(job) for job in jobs}

    def current(target):
        return dict(
            source=hashes[target],
            image=hashlib.sha256(Path(target).read_bytes()).hexdigest(),
        )

    pending = [
        job
        for job in jobs
        if not Path(job["target"]).is_file()
        or previous.get(job["target"]) != current(job["target"])
    ]
    print(f"Rendering {len(pending)} of {len(jobs)} views", flush=True)

    def run(batch):
        selected = pending[batch::2]
        if not selected:
            return
        # Blender and its STL importer have narrower path limits than Python.
        # Render a short, self-contained batch and publish only complete files.
        with TemporaryDirectory(prefix="rack-") as temp:
            scratch = Path(temp)
            staged = copy.deepcopy(selected)
            inputs = {}
            for i, job in enumerate(staged):
                job["target"] = str(scratch / f"view_{i}.png")
                for item in job["objects"]:
                    name = item[0]
                    if name not in inputs:
                        source = scratch / f"mesh_{len(inputs)}.stl"
                        shutil.copyfile(name, source)
                        inputs[name] = str(source)
                    item[0] = inputs[name]
            file = scratch / "jobs.json"
            file.write_text(json.dumps(staged), encoding="utf-8")
            with (CACHE / f"blender_{batch}.log").open("w") as log:
                subprocess.run(
                    [exe, "--background", "--factory-startup", "--python-exit-code", "1",
                     "--python", str(TOOLS / "render.py"), "--", str(file)],
                    stdout=log, stderr=subprocess.STDOUT, check=True,
                )
            for job, destination in zip(staged, selected, strict=True):
                with Image.open(job["target"]) as rendered:
                    if not rendered.getchannel("A").getbbox():
                        raise ValueError(f"Blank assembly view {destination['target']}")
                shutil.copyfile(job["target"], destination["target"])

    with ThreadPoolExecutor(max_workers=min(2,kwargs.get("workers",2))) as pool:
        list(pool.map(run, range(2)))
    previous.update({p: current(p) for p in hashes})
    cachefile.write_text(json.dumps(previous, indent=2), encoding="utf-8")

if __name__=="__main__":
    main()
