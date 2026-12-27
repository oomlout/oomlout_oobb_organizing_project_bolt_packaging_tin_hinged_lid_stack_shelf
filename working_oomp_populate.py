"""Populate one parts_source folder per tin rack design."""
from working_populate import definitions
from oomp_populate_helper import build_oomp_id, write_extras


def main(**kwargs):
    parts = definitions(**kwargs)
    if len({build_oomp_id(record) for record in parts}) != len(parts):
        raise ValueError("Duplicate plate ID")
    write_extras(parts)
    return parts


if __name__ == "__main__":
    main()
