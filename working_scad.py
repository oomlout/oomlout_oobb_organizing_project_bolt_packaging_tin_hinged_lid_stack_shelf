"""Regenerate the original layouts and align each printable component on Z zero."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np
import trimesh

from working_populate import KITS,locations
from working_oomp import write_text
from catalogue import records


ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compile_mesh(code):
    exe = os.getenv("OPENSCAD_EXE") or shutil.which("openscad") or "C:/Program Files/OpenSCAD (Nightly)/openscad.exe"
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"part.scad").write_text(code,encoding="utf-8")
        cmd = [exe,"--hardwarnings","--export-format","binstl","-o","part.stl","part.scad"]
        result = subprocess.run(cmd,cwd=root,capture_output=True,timeout=75,
                                creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        if result.returncode or b"ERROR:" in result.stderr or b"WARNING:" in result.stderr:
            raise RuntimeError(result.stderr.decode(errors="replace")[-550:])
        mesh = trimesh.load_mesh(root/"part.stl")
        if not mesh.is_volume:
            mesh.update_faces(mesh.area_faces>0)
            mesh.remove_unreferenced_vertices()
        if not mesh.is_volume:
            raise ValueError("OpenSCAD produced an open mesh")
        return mesh


def compare(a,b):
    if (a.euler_number!=b.euler_number or not np.allclose(a.bounds,b.bounds,atol=.001)
            or not np.isclose(a.volume,b.volume,rtol=.0001) or not np.isclose(a.area,b.area,rtol=.0001)):
        raise ValueError((a.euler_number,b.euler_number,round(a.volume-b.volume,4),round(a.area-b.area,4),a.bounds,b.bounds))


def source(part):
    values = dict(width=11,depth=24,part=part,positions=locations())
    code = "".join(f"{k} = {json.dumps(v)};\n" for k,v in values.items())
    return code+"\n"+(ROOT/"source_file/rack.scad").read_text(encoding="utf-8")


def stl_hash(path):
    content = path.read_bytes()
    if content.startswith(b"solid "):
        content = content.replace(b"\r\n",b"\n")
    return hashlib.sha256(content).hexdigest()


def single(part):
    return "single" if part=="spacer" else part


def main(**kwargs):
    kwargs.setdefault("filter","")
    kwargs.setdefault("rebuild_stl",False)
    production = json.loads((ROOT/"config/production.json").read_bytes())
    generated = {}

    def body(part):
        if part not in generated:
            code = source(part)
            ref = production.get(part,{})
            old = ROOT/"scad_output"/ref.get("folder","")/"3dpr.stl"
            reuse = (old.is_file() and ref.get("stl")==stl_hash(old)
                     and ref.get("source")==hashlib.sha256(code.encode()).hexdigest())
            if reuse:
                mesh = trimesh.load_mesh(old)
                if kwargs["rebuild_stl"]:
                    compare(mesh,compile_mesh(code))
            else:
                mesh = compile_mesh(code)
            if not mesh.is_volume or mesh.body_count!=(11 if part=="spacer" else 1) or abs(mesh.bounds[0,2])>.0001:
                raise ValueError(part)
            generated[part] = mesh
        return generated[part]

    for folder,p in records(ROOT,kwargs["filter"]):
        d = p["oobb_details"]
        kind = d["kind"]
        if kind not in KITS:
            original = folder/"3dpr.stl"
            mesh = body(kind)
            write_text(folder/"3dpr.scad",source(kind))
            ref = production[kind]
            if not original.exists() or stl_hash(original)!=ref["stl"] or ref["source"]!=hashlib.sha256(source(kind).encode()).hexdigest():
                mesh.export(original)
        for spec in d["printed_pieces"]:
            if spec["source"]=="3dpr":
                continue
            file = folder/spec["source"]
            part = single(spec["part"])
            write_text(file.with_suffix(".scad"),source(part))
            body(part).export(file.with_suffix(".stl"))


if __name__=="__main__":
    main()
