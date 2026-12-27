"""Arrange this project in millimetres. The studio supplies the Blender primitives."""
PART = ROOT / "parts" / "project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_t4066_integrated_bay_extra"


def arrange(**kwargs):
    bench(380,-4)
    for key in ("shelf","cap","tin"):
        mesh(ROOT/"build/showcase"/(key+".stl"),"steel" if key=="tin" else "teal")
    for x in (-75,75):
        for y in (-75,75):
            hardware("bolt35",(x,y,0),(180,0,0))
            hardware("nut6",(x,y,27))
    box("Tin label","white",(0,15,21.05),(76,65,.1))
    camera(371,(0,12,13),(-.8,1.64,.9))
