import unittest
from audit_scene import audit


def fixture():
    return {"source": "/Game/Test", "sourceSha256": "a" * 64,
            "meshes": {"mesh": {"p": [0] * 9, "uv": [0] * 6, "i": [0, 1, 2],
                                "groups": [{"start": 0, "count": 3}]}},
            "materials": {"stone": {}}, "instances": [{"mesh": "mesh",
            "location": [0, 0, 0], "rotation": [0, 0, 0, 1], "scale": [1, 1, 1],
            "materials": ["stone"]}]}


class AuditTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(audit(fixture())["errors"], [])

    def test_bad_geometry_and_references(self):
        scene = fixture()
        scene["meshes"]["mesh"]["i"][2] = 9
        scene["instances"][0]["materials"] = ["missing"]
        scene["instances"][0]["scale"] = [1]
        self.assertEqual(len(audit(scene)["errors"]), 3)

    def test_missing_geometry_must_be_declared(self):
        scene = fixture()
        scene["meshes"]["mesh"] = None
        self.assertTrue(audit(scene)["errors"])
        scene["missing"] = ["mesh"]
        self.assertFalse(audit(scene)["errors"])
        self.assertTrue(audit(scene)["warnings"])


if __name__ == "__main__":
    unittest.main()
