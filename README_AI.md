# Editing tin stack shelves

<!-- workshop:start -->
## Recreate the featured design

[Design](parts/project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_t4066_integrated_bay_extra/README.md) · [Part notes](parts/project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_t4066_integrated_bay_extra/README_AI.md) · [Edit inputs](config/part_details/project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_t4066_integrated_bay_extra/working.yaml) · [Resolved record](parts/project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_t4066_integrated_bay_extra/working.yaml) · [Populated record](parts_source/project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_t4066_integrated_bay_extra/working.yaml)

Full ID `project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_t4066_integrated_bay_extra`

Input | Value
---|---
`kind` | `integrated`
`width` | `11`
`height` | `11`
`depth` | `24`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_t4066_integrated_bay_extra"
output = Path("build") / "recreate" / part.name
output.mkdir(parents=True, exist_ok=True)
cad = shutil.which("openscad")
if not cad:
    raise FileNotFoundError("OpenSCAD")
files = ['part_1/3dpr.scad', 'part_2/3dpr.scad']
for name in files:
    dst = output / Path(name).with_suffix(".stl")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([cad, "-o", str(dst), str(part / name)], check=True)
    assert dst.stat().st_size > 84, dst
```

To rebuild from the editable definition, run `python action_make_all.py --filter project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_t4066_integrated_bay_extra` from the repository root. This updates published files and can also refresh shared indexes.

**Check the result** — Check the tin envelope, shelf clearance and post locations. The separate-post option uses eleven lifters. Retain the original spare IDs. Measure the closed tin including hinge and rolled rim. The fixed-post T4066 bay provides a 21 mm gap.

[Printer project](parts/project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_t4066_integrated_bay_extra/working.3mf) · [Plate assignments](parts/project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_t4066_integrated_bay_extra/plates.yaml) · [Assembly PDF](parts/project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_t4066_integrated_bay_extra/assembly/assembly_instructions.pdf) · [First of 2 indexed pieces](parts/project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_t4066_integrated_bay_extra/part_1/)

## Rebuild the documentation

Edit the full-ID YAML in `config/part_details/` and preserve its taxonomy.

Edit [working_ai.yaml](working_ai.yaml) for descriptions, links and individual design notes. The [templates](showcase/templates/) control the layout. Install the documentation dependencies with `python -m pip install -r showcase/requirements.txt`.

Each design has its own `parts/<full-id>/README_AI.md`. Run `python working_showcase.py` to refresh the workshop sections and `python working_showcase.py --check` to detect drift. Run `python working_showcase.py --render` to rebuild the [Blender scene](showcase/workshop.blend).
<!-- workshop:end -->

Use the [catalogue build](CATALOGUE_BUILD.md). Edit the definitions or the shared model and regenerate the output files. Keep the original three IDs and the tin reference records. Confirm actual heights from the meshes. The T4066 is the only one of these two tins that passes the digital fit checks. The fixed posts are part of the lower shelf and the separate lifters are eleven individual prints.
