"""Version 3 rack components and two single-bay assembly examples."""
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent
PROJECT = "oomlout_oobb_organizing_project_bolt_packaging_tin_hinged_lid_stack_shelf"
URL = "https://github.com/oomlout/"+PROJECT
FAMILY = "oomlout_oobb_organizing_project_bolt_pac"
T4066 = "packaging_tin_hinged_lid_169_mm_width_130_mm_height_18_mm_depth_350_ml_tinware_direct_t4066"
T4005 = "packaging_tin_hinged_lid_a5_220_mm_width_160_mm_height_25_mm_depth_450_ml_tinware_direct_t4005"
KITS = ("integrated","separate")
TITLES = dict(shelf="Shelf with fixed posts",base="Flat frame",spacer="Eleven loose spacers",
              integrated="T4066 / 21 mm gap / fixed posts",separate="T4066 / 24 mm gap / loose spacers")


def fields(d):
    # The 40-character project field and 24 mm family depth keep old OOMP links valid.
    kind = d["kind"]
    prefix = ("project","github","oomlout",FAMILY)
    if kind in KITS:
        return prefix+("version_3_t4066",f"{kind}_bay_extra")
    descriptor = f"version_3_{d['width']}_width_{d['height']}_height_{d['depth']}_mm_depth"
    extra = dict(shelf=(),base=("base_only_extra",),spacer=("lifter_only_extra",))
    return prefix+(descriptor,)+extra[kind]


def identity(d):
    return "_".join(fields(d))


def key(kind):
    return identity(dict(kind=kind,width=11,height=11,depth=24))


def title(d):
    return TITLES[d["kind"]]


def locations():
    # Five posts across the rear. The two corner posts alone flank the opening.
    points = []
    for x in (-75,75):
        for y in (-75,-30,30,75):
            points.append((x,y))
    for x in (-45,0,45):
        points.append((x,-75))
    return points


def ties(d):
    return [p for p in locations() if d["kind"]=="separate" or min(map(abs,p))==75]


def pieces(kind):
    rows = []
    if kind=="integrated":
        rows.append(dict(role="shelf",part="shelf",name="Shelf with posts",quantity=1,plate=1))
        rows.append(dict(role="cap",part="base",name="Top frame",quantity=1,plate=2))
    elif kind=="separate":
        rows.append(dict(role="base",part="base",name="Bottom frame",quantity=1,plate=1))
        rows.append(dict(role="spacer",part="spacer",name="Spacer",quantity=11,plate=1))
        rows.append(dict(role="cap",part="base",name="Top frame",quantity=1,plate=2))
    else:
        rows.append(dict(role=kind,part=kind,name="Spacer" if kind=="spacer" else TITLES[kind],
                         quantity=11 if kind=="spacer" else 1,plate=1))
    for i,r in enumerate(rows,1):
        r.update(index=i,slot=1)
    return rows


def instructions(d):
    steps = []
    hardware = {}
    if d["kind"] in KITS:
        loose = d["kind"]=="separate"
        length = 40 if loose else 35
        count = len(ties(d))
        hardware["bolt"] = dict(source=f"bolt{length}",name=f"M6 x {length} bolt",quantity=count)
        hardware["nut"] = dict(source="nut",name="M6 nut",quantity=count)
        hardware["tin"] = dict(source="tin",name="T4066 tin",quantity=1)
        steps.append(dict(title="Start the bolts",add=["base" if loose else "shelf","bolt"],
                          action=("Pass eleven bolts up through the bottom frame." if loose else
                                  "Point the posts up. Pass four bolts up through the corners.")+
                                 " Face the edge with just two corner holes towards you."))
        steps.append(dict(title="Fit the top",add=["spacer","cap"] if loose else ["cap"],
                          action=("Slide one spacer onto each bolt. " if loose else "")+
                                 "Lower the top frame. Match all eleven holes and keep the five-hole edge at the back."))
        steps.append(dict(title="Secure the frame",add=["nut"],
                          action=f"Start all {count} nuts by hand. Check thread engagement and tighten evenly without bowing either frame."))
        steps.append(dict(title="Test the tin",add=["tin"],
                          action="Slide the closed tin in narrow end first. Leave the front projecting for a grip. Remove the tin before opening it."))
    return dict(hardware=hardware,steps=steps)


def definition(path):
    d = yaml.safe_load(path.read_bytes())
    kind = d["kind"]
    if kind not in TITLES or identity(d)!=path.parent.name or (d["width"],d["height"],d["depth"])!=(11,11,24):
        raise ValueError(path)
    specs = d["printed_pieces"]
    if specs!=pieces(kind):
        raise ValueError(f"Check printed pieces in {path}")
    for spec in specs:
        spec["source"] = f"part_{spec['index']}/3dpr" if kind in KITS or kind=="spacer" else "3dpr"
    fields_id = fields(d)
    record = dict(name="version_3",classification="project",type="github",size="oomlout",color=FAMILY,
                  description_main=fields_id[4],description_extra=fields_id[5] if len(fields_id)>5 else "",
                  manufacturer="",part_number="",width=11,height=11,depth=24,thickness=24,
                  full_rotations=[0,0,0],full_shift=[0,0,0],oobb_details=d,assembly_details=instructions(d))
    for i,value in enumerate(fields_id,1):
        record[f"taxonomy_{i}"] = value
    return record


def definitions(**kwargs):
    kwargs.setdefault("root",ROOT)
    kwargs.setdefault("filter","")
    parts = []
    for path in sorted((Path(kwargs["root"])/"config/part_details").glob("*/working.yaml")):
        if kwargs["filter"] in path.parent.name:
            parts.append(definition(path))
    if not parts:
        raise ValueError("No matching design")
    return parts
