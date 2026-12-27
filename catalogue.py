"""Shared entry points for the active tin rack catalogue."""
import json
from pathlib import Path
import yaml
from working_populate import ROOT, definitions, identity


def read_yaml(path):
    return yaml.load(path.read_bytes(), Loader=getattr(yaml,"CSafeLoader",yaml.SafeLoader))


def config(root=ROOT):
    return json.loads((root/"catalogue.json").read_bytes())


def records(root=ROOT,part_filter=""):
    result = []
    for design in definitions(root=root,filter=part_filter):
        key = identity(design["oobb_details"])
        folder = root/"parts"/key
        path = folder/"working.yaml"
        if folder.is_symlink() or path.is_symlink():
            raise ValueError(f"Unexpected linked record: {path}")
        part = read_yaml(path)
        if part.get("id") != key or any(part.get(k)!=v for k,v in design.items() if k != "name"):
            raise ValueError(f"Stale working record at {path}")
        result.append((folder,part))
    return result
