"""Materialise the tin shelf taxonomy and physical labels without desktop automation."""
from functools import lru_cache
from pathlib import Path

import yaml
from jinja2 import Template

from catalogue import ROOT, read_yaml
from working_populate import title as plate_title, definitions, identity as plate_id
from oomp_labels import printed_codes, alpha_codes

PROJECT = "oomlout_oobb_organizing_project_bolt_packaging_tin_hinged_lid_stack_shelf"


def write_text(path, text):
    payload = text.encode("utf-8")
    if path.is_file() and path.read_bytes() == payload:
        return
    path.parent.mkdir(exist_ok=True, parents=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(payload)
    tmp.replace(path)


@lru_cache(maxsize=4)
def label_template(root):
    path = root/"source_file/template_jinja/template_jinja_label_oomlout_76_2_mm_50_8_mm/working.svg.j2"
    return Template(path.read_text(encoding="utf-8"))


def materialise(root, source):
    import oomp
    identity = source.parent.name
    data = read_yaml(source)
    folder = root/"parts"/identity
    if source.is_symlink() or source.parent.is_symlink() or folder.is_symlink():
        raise ValueError(f"Linked catalogue entry: {identity}")
    if data.get("id", identity) != identity or oomp.get_id(**data) != identity:
        raise ValueError(f"Invalid source taxonomy: {identity}")
    target = folder/"working.yaml"
    part = read_yaml(target) if target.exists() else {}
    if part.get("id", identity) != identity:
        raise ValueError(f"Unexpected part at {target}")
    # The Jinja label is rendered here. Do not re-queue old desktop jobs with stale metadata.
    part.pop("oomlout_ai_roboclick_1", None)
    generated = oomp.add_part(make_files=False, **data)
    generated.pop("make_files", None)
    part.pop("kwargs", None)
    part.pop("kwargs",None)
    part.update(generated)
    title = identity.replace("_", " ")
    alpha, phrase = printed_codes(part)
    url = f"https://github.com/oomlout/{PROJECT}/tree/main/parts/{identity}"
    part.update(name_space=title, name_proper=plate_title(data["oobb_details"]), name_upper=title.upper(),
                project_name=PROJECT, directory=f"parts/{identity}",
                md5_6_alpha=alpha, md5_6_alpha_upper=alpha.upper(),
                md5_6_alpha_legacy=alpha_codes(part["md5"])[0],
                bip_39_4_word_underscore=phrase, bip_39_4_word_space=phrase.replace("_", " "),
                link_github=url, link_main=url, link_redirect=url)
    part.setdefault("url_chat", "")
    label = label_template(root).render(p=part)
    write_text(target, yaml.dump(part, Dumper=getattr(yaml, "CSafeDumper", yaml.SafeDumper),
                                 allow_unicode=True, indent=4))
    write_text(folder/"label_oomp.svg", label)
    return part


def main(**kwargs):
    root = Path(kwargs.get("root", ROOT))
    selection = kwargs.get("filter", "")
    count = 0
    for design in definitions(root=root,filter=selection):
        key = plate_id(design["oobb_details"])
        materialise(root,root/"parts_source"/key/"working.yaml")
        count += 1
    if not count:
        raise ValueError(f"No parts match {selection!r}")
    print(f"Materialised {count} tin rack designs and labels")
    return count


if __name__ == "__main__":
    main()
