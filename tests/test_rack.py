import unittest
import yaml
from pathlib import Path
from tempfile import TemporaryDirectory
from working_populate import ROOT,T4066,T4005,locations,ties,definitions,definition,identity
from working_fit import dimensions
from working_3mf import layout


class TinRack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = definitions()
        cls.by_kind = {p["oobb_details"]["kind"]:p["oobb_details"] for p in cls.entries}

    def test_footprint(self):
        self.assertEqual(len(set(locations())),11)
        self.assertEqual(sum(y==75 for x,y in locations()),2)
        self.assertEqual(sum(y==-75 for x,y in locations()),5)
        self.assertEqual(len(ties(self.by_kind["separate"])),11)
        self.assertEqual(len(ties(self.by_kind["integrated"])),4)

    def test_replacement_ids(self):
        active = {identity(p["oobb_details"]) for p in self.entries}
        self.assertEqual(len(active),5)
        for f in (ROOT/"scad_output").glob("version_3*"):
            self.assertIn("project_github_oomlout_oomlout_oobb_organizing_project_bolt_pac_"+f.name,active)

    def test_envelopes(self):
        self.assertEqual(dimensions(T4066),(130,169,18))
        self.assertEqual(dimensions(T4005),(160,220,25))

    def test_plates(self):
        self.assertEqual({k:[len(s) for _,s in layout(d)] for k,d in self.by_kind.items()},
                         dict(shelf=[1],base=[1],spacer=[11],integrated=[1,1],separate=[12,1]))
        for entry in self.entries:
            plan = entry["assembly_details"]
            if plan["steps"]:
                roles = [p["role"] for p in entry["oobb_details"]["printed_pieces"]]
                self.assertCountEqual(roles+list(plan["hardware"]),[k for s in plan["steps"] for k in s["add"]])

    def test_incomplete_spacer_set(self):
        key = identity(self.by_kind["separate"])
        data = yaml.safe_load((ROOT/"config/part_details"/key/"working.yaml").read_bytes())
        data["printed_pieces"][1]["quantity"] = 10
        with TemporaryDirectory() as tmp:
            p = Path(tmp)/key/"working.yaml"
            p.parent.mkdir()
            p.write_text(yaml.safe_dump(data))
            with self.assertRaises(ValueError):
                definition(p)


if __name__=="__main__":
    unittest.main()
