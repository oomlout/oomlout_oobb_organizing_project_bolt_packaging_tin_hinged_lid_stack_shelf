# project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_11_width_11_height_24_mm_depth_lifter_only_extra · reproduction

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_11_width_11_height_24_mm_depth_lifter_only_extra/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_11_width_11_height_24_mm_depth_lifter_only_extra/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_11_width_11_height_24_mm_depth_lifter_only_extra`

Input | Value
---|---
`kind` | `spacer`
`width` | `11`
`height` | `11`
`depth` | `24`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_11_width_11_height_24_mm_depth_lifter_only_extra"
output = Path("build") / "recreate" / part.name
output.mkdir(parents=True, exist_ok=True)
cad = shutil.which("openscad")
if not cad:
    raise FileNotFoundError("OpenSCAD")
files = ['3dpr.scad', 'part_1/3dpr.scad']
for name in files:
    dst = output / Path(name).with_suffix(".stl")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([cad, "-o", str(dst), str(part / name)], check=True)
    assert dst.stat().st_size > 84, dst
```

To rebuild from the editable definition, run `python action_make_all.py --filter project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_version_3_11_width_11_height_24_mm_depth_lifter_only_extra` from the repository root. This updates published files and can also refresh shared indexes.

**Check the result** — Check the tin envelope, shelf clearance and post locations. The separate-post option uses eleven lifters. Retain the original spare IDs.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [First of 1 indexed pieces](part_1/)
<!-- workshop:end -->
