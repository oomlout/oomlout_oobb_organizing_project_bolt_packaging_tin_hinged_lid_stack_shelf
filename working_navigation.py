"""Keep historical navigation in place alongside the active OOBB hierarchy."""
from catalogue import ROOT,records
from working_populate import fields
from working_oomp import write_text


def leaf(p):
    return ROOT.joinpath("navigation_oobb",*fields(p["oobb_details"]))


def main(**kwargs):
    selected = kwargs.get("filter","")
    for folder,p in records(ROOT,selected):
        path = leaf(p)
        target = "../"*len(path.relative_to(ROOT).parts)+"parts/"+folder.name+"/"
        write_text(path/"oomp_id.txt",folder.name+"\n")
        write_text(path/"README.md",f'# {p["name_proper"]}\n\n[Open the print guide and downloads]({target})\n')
    if not selected:
        write_text(ROOT/"navigation_oobb/README.md","# Hinged tin shelves\n\n[Picker](../readme.md) | [Taxonomy](project/github/oomlout/oomlout_oobb_organizing_project_bolt_pac/)\n")


if __name__=="__main__":
    main()
