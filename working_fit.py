"""Use the actual printed solids, simplified M6 hardware and closed rectangular tin envelopes."""
from itertools import combinations
import re
import numpy as np
import trimesh
from catalogue import ROOT,read_yaml
from working_populate import locations,ties,KITS,T4066,T4005


def dimensions(key):
    record = read_yaml(ROOT/"parts"/key/"working.yaml")
    if record["id"]!=key:
        raise ValueError(key)
    long,short,height = map(int,re.search(r"(\d+)_mm_width_(\d+)_mm_height_(\d+)_mm_depth",key).groups())
    return short,long,height


def envelope(key,travel=0):
    width,length,height = dimensions(key)
    # Rear stops end at Y=-68. Leave a millimetre behind the tin.
    return trimesh.creation.box([width,length+travel,height]).apply_translation([0,-67+(length+travel)/2,3+height/2])


def bolt(length):
    head = trimesh.creation.cylinder(10/np.sqrt(3),4,sections=6).apply_translation([0,0,-2])
    shaft = trimesh.creation.cylinder(3,length,sections=48).apply_translation([0,0,length/2])
    return trimesh.boolean.union([head,shaft],engine="manifold")


def nut():
    blank = trimesh.creation.cylinder(10/np.sqrt(3),5,sections=6)
    hole = trimesh.creation.cylinder(3.1,7,sections=48)
    return trimesh.boolean.difference([blank,hole],engine="manifold").apply_translation([0,0,2.5])


def repeat(mesh,points,z):
    return trimesh.util.concatenate([mesh.copy().apply_translation([x,y,z]) for x,y in points])


def fitted(folder,d):
    loose = d["kind"]=="separate"
    top = 27 if loose else 24
    meshes = {}
    for spec in d["printed_pieces"]:
        body = trimesh.load_mesh(folder/(spec["source"]+".stl"))
        role = spec["role"]
        if role=="cap":
            body.apply_translation([0,0,top])
        if role=="spacer":
            body = repeat(body,locations(),3)
        meshes[role] = body
    meshes["bolt"] = repeat(bolt(40 if loose else 35),ties(d),0)
    meshes["nut"] = repeat(nut(),ties(d),top+3)
    meshes["tin"] = envelope(T4066)
    return meshes


def interference(a,b):
    hit = trimesh.boolean.intersection([a,b],engine="manifold")
    return abs(float(np.einsum("ij,ij->",hit.triangles[:,0],hit.triangles_cross)/6)) if len(hit.faces) else 0


def check(folder,d):
    if d["kind"] not in KITS:
        return {}
    m = fitted(folder,d)
    results = {}
    for (a,u),(b,v) in combinations(m.items(),2):
        results[f"{a}/{b}"] = interference(u,v)
    travel = envelope(T4066,180)
    for k,body in m.items():
        if k!="tin":
            results[f"slide/{k}"] = interference(travel,body)
    if max(results.values())>.0002:
        raise ValueError((folder.name,results))
    lower = m["spacer"] if "spacer" in m else m["shelf"]
    assert np.isclose(lower.bounds[1,2],m["cap"].bounds[0,2])
    assert np.isclose(m["cap"].bounds[0,2]-m["tin"].bounds[1,2],6 if "spacer" in m else 3)
    assert interference(lower,envelope(T4005))>0
    assert interference(m["cap"],envelope(T4005))>0
    return results
