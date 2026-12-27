"""Build the T4066 selector, replacement guides and dimensional reference."""
import csv
import io
from catalogue import ROOT,records
from working_populate import PROJECT,URL,key,title,KITS,T4066,T4005
from working_oomp import write_text
from working_assembly import print_note,NOTICE
from working_fit import dimensions

RAW = f"https://raw.githubusercontent.com/oomlout/{PROJECT}/main/parts"
NOTES = {
    "shelf":"The lower shelf has eleven posts fused to the 3 mm frame. Add one flat frame above the posts for a 21 mm clear gap.",
    "base":"The base-only print is a flat 3 mm frame. Use one as the top of the fixed-post bay or two as the floor and top of the loose-spacer bay.",
    "spacer":"The original lifter layout has eleven separate 24 mm tubes. Use one on each of eleven bolts between two flat frames.",
    "integrated":"Use the shelf with fixed posts plus one flat top. Only the four corner holes take bolts in this example.",
    "separate":"Use a flat frame above and below eleven individual spacers. Each spacer needs its own bolt in this example."
}


def row(p):
    d = p["oobb_details"]
    name = d["kind"]
    kit = name in KITS
    base = f"{RAW}/{p['id']}"
    gap = {"integrated":21,"separate":24}.get(name)
    return dict(id=p["id"],name=title(d),plates=2 if kit else 1,
                prints=sum(s["quantity"] for s in d["printed_pieces"]),
                printed_height_mm={"integrated":27,"separate":30,"shelf":24,"base":3,"spacer":24}[name],
                clear_gap_mm=gap or "",headroom_mm=gap-dimensions(T4066)[2] if kit else "",
                m6_count=len_of_bolts(p),bolt_length_mm={"integrated":35,"separate":40}.get(name,""),
                description=NOTES[name],guide=p["link_github"],project=base+"/working.3mf",
                stl="" if kit else base+"/3dpr.stl",pdf=base+"/assembly/assembly_instructions.pdf" if kit else "",
                offline=base+"/assembly/assembly_instructions.html" if kit else "")


def len_of_bolts(p):
    return p["assembly_details"]["hardware"].get("bolt",{}).get("quantity","")


def csv_text(items):
    out = io.StringIO()
    writer = csv.DictWriter(out,fieldnames=list(row(items[0][1])),lineterminator="\n")
    writer.writeheader()
    for _,p in items:
        writer.writerow(row(p))
    return out.getvalue()


def guide(p):
    d = p["oobb_details"]
    kind = d["kind"]
    r = row(p)
    heading = f"""# {title(d)}

[Selector]({URL}) | [Print project](working.3mf) | [Plate contents](plates.yaml) | [Label](label_oomp.svg)

![{title(d)}](3dpr_presentation.png)

{NOTES[kind]} {print_note(d)}

"""
    if kind not in KITS:
        heading += f"""[STL layout](3dpr.stl) | [OpenSCAD](3dpr.scad)

Actual print height is **{r['printed_height_mm']} mm**. The 24 mm depth field in the legacy ID identifies the family. The eleven holes are 6.5 mm across. The front edge has just the two corners. The back has five holes.

"""
        if kind=="spacer":
            heading += "[Single spacer STL](part_1/3dpr.stl) | [Single spacer source](part_1/3dpr.scad)\n\n"
        if kind!="spacer":
            heading += f"[Build the 21 mm bay]({URL}/tree/main/parts/{key('integrated')})\n\n"
        if kind!="shelf":
            heading += f"[Build the 24 mm bay]({URL}/tree/main/parts/{key('separate')})\n\n"
    else:
        heading += f"""[Illustrated assembly PDF](assembly/assembly_instructions.pdf) | [Save offline HTML]({r['offline']}) | [Parts CSV](assembly/parts.csv) | [Page preview](assembly/contact_sheet.png)

## Print list

| Plate | Piece | Quantity | Files |
| --- | --- | --- | --- |
"""
        for spec in d["printed_pieces"]:
            i = spec["index"]
            heading += f"| {spec['plate']} | [{spec['name']}](part_{i}/) | {spec['quantity']} | [STL](part_{i}/3dpr.stl) / [OpenSCAD](part_{i}/3dpr.scad) |\n"
        heading += "\n## Hardware and tin\n\n"
        for spec in p["assembly_details"]["hardware"].values():
            heading += f"- {spec['quantity']} x {spec['name']}\n"
        heading += f"""
These example lengths assume fully threaded bolts and plain nuts. Check the actual thread reach. The bolt heads form the feet. The printed stack alone is {r['printed_height_mm']} mm high.

## Assembly

"""
        for i,step in enumerate(p["assembly_details"]["steps"],1):
            heading += f"{i}. **{step['title']}**. {step['action']}\n"
        heading += f"""
The 130 mm end of the [T4066]({URL}/tree/main/parts/{T4066}) passes between the side posts with 3 mm nominal clearance each side. The {r['clear_gap_mm']} mm opening leaves {r['headroom_mm']} mm above the closed tin. With a 1 mm rear gap the tin projects 20 mm beyond the front edge. The A5 T4005 cannot pass between the posts.

"""
    return heading+NOTICE+" Check the hinge and rolled edges on the actual tin.\n"


def selector(items):
    by_kind = {p["oobb_details"]["kind"]:row(p) for _,p in items}
    example = key("integrated")
    text = f"""# Stack shelves for hinged tins

Slide the closed **T4066** tin into a 164 x 164 mm rack. Choose the fixed posts for fewer pieces or loose spacers for an extra 3 mm of clearance. Each example holds one tin.

[![Fixed-post rack with the tin envelope in orange](parts/{example}/3dpr_presentation.png)](parts/{example}/)

[Measurements and links](sizes.csv) | [All seven plates](output/main/README.md) | [Rebuild](CATALOGUE_BUILD.md)

## Choose one bay

Each 3MF below contains two plates. Print each plate once. Save the HTML file and open it locally for the illustrated steps, PDF and parts list.

| Build | Printed pieces | Above lid | Hardware | Downloads |
| --- | --- | --- | --- | --- |
"""
    for kind in KITS:
        r = by_kind[kind]
        text += f"| [{r['name']}](parts/{r['id']}/) | {r['prints']} | {r['headroom_mm']} mm | {r['m6_count']} M6 x {r['bolt_length_mm']} bolts and {r['m6_count']} nuts | [3MF]({r['project']}) / [PDF](parts/{r['id']}/assembly/assembly_instructions.pdf) / [HTML]({r['offline']}) |\n"
    text += f"""
The fixed-post shelf already includes a 3 mm frame. Its 24 mm total height gives 21 mm of space above the floor. The separate 24 mm spacers sit on a flat frame, so they leave the full 24 mm clear.

## Which tin fits?

| Tin | Closed dimensions | CAD result |
| --- | --- | --- |
| [Tinware Direct T4066](parts/{T4066}/) | 169 x 130 x 18 mm | Both builds. Insert the 130 mm end first. |
| [Tinware Direct T4005 A5](parts/{T4005}/) | 220 x 160 x 25 mm | Too wide for the 136 mm opening and too tall for either gap. |

The orange box represents the nominal outside dimensions. At a 1 mm gap to the rear stops, 20 mm projects from the opening for a grip. Pull the tin out before opening the lid. Test the real hinge and rim.

## Replacement prints

| Layout | Quantity | Printed height | Files |
| --- | --- | --- | --- |
"""
    for kind in ("shelf","base","spacer"):
        r = by_kind[kind]
        text += f"| [{r['name']}](parts/{r['id']}/) | {r['prints']} | {r['printed_height_mm']} mm | [3MF]({r['project']}) / [STL]({r['stl']}) / [SCAD](parts/{r['id']}/3dpr.scad) |\n"
    return text+f"""
[Print just one spacer](parts/{key('spacer')}/part_1/) | [Original version 3 layouts](scad_output/)

## Stacking more levels

Keep all openings on the same side. For N fixed-post bays, use N integrated shelves and one flat top. For N loose-spacer bays use N + 1 flat frames and 11 spacers per gap. The printed height is 24N + 3 mm or 27N + 3 mm respectively. Check the full stack height and nut engagement when selecting longer fasteners. The supplied hardware examples and fit checks cover one bay only.

{NOTICE} Short codes require the separate OOMP redirect index. PDF links point directly to GitHub.
"""


def main(**kwargs):
    selected = kwargs.get("filter","")
    items = records(ROOT,selected)
    for f,p in items:
        write_text(f/"README.md",guide(p))
    if not selected:
        write_text(ROOT/"readme.md",selector(items))
        write_text(ROOT/"sizes.csv",csv_text(items))


if __name__=="__main__":
    main()
