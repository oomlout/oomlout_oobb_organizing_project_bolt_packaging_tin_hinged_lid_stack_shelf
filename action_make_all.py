"""Rebuild all tin rack designs or a subset by full taxonomy ID."""
import argparse
from pathlib import Path
import os
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent


def main(**kwargs):
    kwargs.setdefault("filter","")
    kwargs.setdefault("slice_profiles",False)
    kwargs.setdefault("rebuild_stl",False)
    kwargs.setdefault("workers",3)
    if kwargs["workers"]<1:
        raise ValueError("At least one worker is required")
    import working_oomp_populate
    import working_oomp
    import working_scad
    import working_fit
    import working_3mf
    import working_render
    import working_assembly
    import working_navigation
    import working_readmes
    import working_verify
    from catalogue import records

    initial = Path.cwd()
    try:
        os.chdir(ROOT)
        working_oomp_populate.main(**kwargs)
        working_oomp.main(**kwargs)
        working_scad.main(**kwargs)
        for folder,part in records(ROOT,kwargs["filter"]):
            working_fit.check(folder,part["oobb_details"])
        working_3mf.main(**kwargs)
        working_render.main(**kwargs)
        working_assembly.main(**kwargs)
        working_navigation.main(**kwargs)
        working_readmes.main(**kwargs)
        working_verify.main(filter=kwargs["filter"],require_slice=kwargs["slice_profiles"])
    finally:
        os.chdir(initial)


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--filter",default="",help="Build matching leaves only, without global indexes")
    parser.add_argument("--slice",dest="slice_profiles",action="store_true")
    parser.add_argument("--rebuild-stl",action="store_true")
    parser.add_argument("--workers",type=int,default=3)
    main(**vars(parser.parse_args()))


if __name__ == "__main__":
    cli()
    import working_showcase
    working_showcase.main(render=True)
