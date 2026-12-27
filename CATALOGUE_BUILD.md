# Building the hinged tin shelves

[Selector](readme.md) | [Definitions](config/part_details/) | [Dimensions](sizes.csv) | [Print projects](output/main/)

## Environment

Use Python 3.12 on Windows with [OOMP](https://github.com/oomlout/oomlout_oomp_version_5) and oomp_populate_helper importable. Install OpenSCAD Nightly with Manifold, Blender and Bambu Studio. Put them on PATH or set OPENSCAD_EXE, BLENDER_EXE and BAMBU_STUDIO_EXE. A short checkout path is useful on Windows.

~~~powershell
python -m pip install -r requirements-catalogue.txt
python -m playwright install chromium
python -B -m unittest discover -s tests
python action_make_all.py --filter t4066_separate_bay_extra --slice
python action_make_all.py --slice
python -B working_verify.py --require-slice --scad
python -B action_check_viewers.py
~~~

Use --filter to match a substring of the full catalogue ID. This updates matching leaves, print plates, instructions and navigation records. Run the full build for the combined 3MF, CSV and indexes. Omit --slice during iteration. Set --workers 1 to reduce simultaneous processes. The working.py and action_generate_all_no_click.py entry points use the same build.

## Source of each output

1. [Populate](working_populate.py) declares print roles, quantities, plate assignments, purchased hardware and assembly steps. Keep stable piece indices. Each editable definition folder must match its ID. The two OOMP stages produce parts_source, materialised part records and labels.
2. [The rack model](source_file/rack.scad) generates the shelf, frame, eleven spacers or a single spacer. The original project field ends in bolt_pac. Preserve the truncated field and the 24 mm family descriptor in the three original IDs. The base-only frame is 3 mm thick. The legacy CAD and navigation exports stay available as reference files.
3. [Geometry](working_scad.py) reuses the original STL triangles only when both code and geometry match the recorded hashes. Missing files can be rebuilt. Add --rebuild-stl to also compile and compare retained layouts. The full verifier compares OpenSCAD exports, mesh topology, surface area, volume and bounds and checks all eleven 6.5 mm holes.
4. [Printer projects](working_3mf.py) place every spacer as a separate editable object. Each kit has two plates. The replacement layouts and complete kits share one seven-plate collection. A kit's individual STLs live in part_1, part_2 and, where needed, part_3. The spacer file is one physical tube. Print the quantity in the inventory.
5. [Fit checks](working_fit.py) use the real printed meshes, simplified M6 bolts and nuts, and rectangular tin envelopes from the two original records. They test full insertion from the open side and check that the A5 envelope intersects the rack. Model dimensions exclude threads and manufacturing variation. Screw lengths and the two example stacks are assembly choices. The original repository supplied component geometry only.
6. Blender uses the shared OOBB studio. The booklet stage publishes individual A4 pages, cards, parts CSV, contact sheet, PDF and offline viewer. Each viewer embeds its own PDF and parts CSV. Indexed OOMP shortcuts depend on the separate redirect index. GitHub links identify the actual part records.

The fit checks do not establish physical fit, suitable stack height, tipping resistance or load capacity. Check a closed tin and your fasteners before building more levels.
