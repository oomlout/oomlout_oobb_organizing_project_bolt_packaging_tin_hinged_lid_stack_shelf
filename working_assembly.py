"""Publish labelled print leaves, landscape A4 books and self-contained viewers."""
import csv
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import yaml
from PIL import Image,ImageDraw,ImageFont

from catalogue import ROOT,records
from components.wire_assembly import assembly_booklet,assembly_viewer
from working_populate import URL,title,KITS
from working_fit import check
from working_render import stage_for,TOOLS
from working_printed_pieces import describe,write_exports,book_part,digest
from working_oomp import write_text

NOTICE = "AI-generated CAD illustrations. Physical fit and load capacity are untested."


def print_note(d):
    if d["kind"]=="separate":
        return "Print both plates. Plate 1 has the bottom frame and eleven spacers. Plate 2 has the second flat frame."
    if d["kind"]=="integrated":
        return "Print both plates. Plate 1 has the shelf with posts. Plate 2 has the flat top frame."
    if d["kind"]=="spacer":
        return "Print eleven upright spacers for one loose-post bay. The single STL in part_1 contains one spare."
    return "Print the frame flat. Keep all eleven bores clear."


def prepare_pieces(folder,p,raw):
    d = p["oobb_details"]
    steps = p["assembly_details"]["steps"]
    specs = []
    for piece in d["printed_pieces"]:
        number = next((i for i,step in enumerate(steps,1) if piece["role"] in step["add"]),1)
        specs.append(dict(piece,step=number))
    rows = describe(folder,specs)
    for row in rows:
        leaf = folder/row["folder"]
        with Image.open(raw/f"part_{row['role']}.png") as picture:
            picture.thumbnail((320,320),Image.Resampling.LANCZOS)
            picture.save(leaf/"3dpr.png")
        spec = specs[row["index"]-1]
        row.update(quantity=spec["quantity"],plate=spec["plate"],filament=1,usage=print_note(d))
        for ext in ("png","stl","scad"):
            row[ext+"_sha256"] = digest(leaf/("3dpr."+ext))
        write_text(leaf/"piece.yaml",yaml.safe_dump(row,sort_keys=False))
    return write_exports(folder,rows)


def inventory(p,rows):
    hardware = json.loads((ROOT/"source_file/hardware.json").read_bytes())
    items = {}
    for row in rows:
        item = book_part(row,URL)
        item.update(md5=p["md5"],plate=row["plate"],quantity=row["quantity"],step=row["step"],bip_url=row["links"]["bip"],
                    md5_url=row["links"]["md5"],oomp_url=row["links"]["oomp"])
        items[row["role"]] = item
    for key,spec in p["assembly_details"]["hardware"].items():
        item = dict(hardware[spec["source"]],key=key,name=spec["name"],quantity=spec["quantity"])
        if "short_url" in item:
            item["short_label"] = item["short_url"].removeprefix("https://")
        items[key] = item
    steps = []
    added = []
    for i,step in enumerate(p["assembly_details"]["steps"],1):
        loose = {}
        for key in step["add"]:
            if items[key].setdefault("step",i)!=i:
                raise ValueError(key)
            loose[key] = items[key]["quantity"]
            added.append(key)
        steps.append(dict(step,key=f"step_{i:02d}",number=i,loose_parts=loose))
    if sorted(added)!=sorted(items):
        raise ValueError(f"Assembly inventory mismatch at {p['id']}")
    return items,steps


def sheet(folder,raw,d):
    page = Image.new("RGB",(1440,808),"#f6f4ef")
    draw = ImageDraw.Draw(page)
    ink = "#243a3b"
    def face(size):
        file = Path("C:/Windows/Fonts/segoeui.ttf")
        return ImageFont.truetype(str(file),size) if file.exists() else ImageFont.load_default(size=size)
    draw.text((38,18),title(d),fill=ink,font=face(30))
    kit = d["kind"] in KITS
    labels = ("T4066 envelope in orange","Top off, opening at the bottom of this view") if kit else ("Print orientation","Post and hole positions")
    views = ("book_cover","winding") if kit else ("bed","face")
    for i,(key,label) in enumerate(zip(views,labels)):
        with Image.open(raw/(key+".png")) as picture:
            picture = picture.convert("RGBA")
            picture.thumbnail((630,630),Image.Resampling.LANCZOS)
            page.paste(picture,(i*720+(720-picture.width)//2,375-picture.height//2),picture)
        draw.text((38+i*720,690),label,fill=ink,font=face(25))
    draw.text((38,752),NOTICE,fill="#465f5c",font=face(20))
    page.save(folder/"3dpr_presentation.png")


def publish(item):
    folder,p = item
    d = p["oobb_details"]
    output = folder/"assembly"
    raw = stage_for(folder)/"raw"
    kit = d["kind"] in KITS
    if kit:
        with Image.open(raw/"book_cover.png") as image:
            image.save(folder/"3dpr.png")
            image.thumbnail((300,300),Image.Resampling.LANCZOS)
            image.save(folder/"3dpr_300.png")
    if d["kind"]=="spacer":
        prepare_pieces(folder,p,raw)
    if not kit:
        sheet(folder,raw,d)
        return folder.name
    rows = prepare_pieces(folder,p,raw)
    output.mkdir(exist_ok=True)
    items,steps = inventory(p,rows)
    fields = ["part","quantity","identity","md5","md5_6_alpha","short_url","identity_source",
              "index","plate","step","bip_url","md5_url","oomp_url","key"]
    with (output/"parts.csv").open("w",newline="",encoding="utf-8") as stream:
        writer = csv.DictWriter(stream,fieldnames=fields,extrasaction="ignore",lineterminator="\n")
        writer.writeheader()
        for obj in items.values():
            writer.writerow(dict(obj,part=obj["name"],identity=obj["id"]))
    details = [print_note(d),"Orange represents the closed T4066 tin (130 mm across, 169 mm long, 18 mm high). The A5 T4005 is too large."]
    details.extend(f"{step['number']}. {step['action']}" for step in steps)
    gap = 24 if d["kind"]=="separate" else 21
    details.append(f"The {gap} mm gap leaves {gap-18} mm above the closed tin. Allow about 20 mm projection at the open end. Bolt heads sit underneath.")
    details.append(NOTICE)
    book = dict(cover_title="Hinged tin shelf",cover_subtitle=title(d),
                logo_svg="source_file/oomlout_logo_unshaded_original.svg",logo_symbol_subpaths=3,
                project_url=URL,project_name=p["id"],holder_url=p["link_github"],
                details_title="Build one bay for a T4066 tin",
                details=details,parts_title="Parts",summary_title="Printed parts",hardware_title="Hardware and tin",
                rear_caption="Top off, open edge below",
                front_caption="Opening with the tin in place",
                summary_step=True,summary_view="book_cover",signature_pages=4,
                viewer_layout="a4-landscape-four-step",viewer_start="page-01")
    data = dict(style=json.loads((TOOLS/"style.json").read_bytes()),parts=items,steps=steps,
                printed_keys=[r["role"] for r in rows],configuration_title=title(d),
                physical_item_count=sum(p["quantity"] for p in items.values()),book=book,
                intersections_mm3=check(folder,d),
                source_sha256={key:digest(folder/key) for key in
                               ["working.3mf"]+[s["source"]+".stl" for s in d["printed_pieces"]]})
    assembly_booklet.publish(output=output,data=data,raw=raw)
    assembly_booklet.review_outputs(output=output,data=data)
    assembly_viewer.publish(output=output,data=data)
    sheet(folder,raw,d)
    return folder.name


def main(**kwargs):
    kwargs.setdefault("workers",2)
    items = records(ROOT,kwargs.get("filter",""))
    with ProcessPoolExecutor(max_workers=min(3,kwargs["workers"])) as pool:
        for i,name in enumerate(pool.map(publish,items),1):
            print(f"Assembly {i}/{len(items)} {name}",flush=True)


if __name__=="__main__":
    main()
