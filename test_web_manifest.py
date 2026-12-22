import hashlib
import tempfile
import unittest
from pathlib import Path
from web_manifest import convert

class ManifestTests(unittest.TestCase):
    def test_audio_and_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "step.wav").write_bytes(b"sample")
            result = convert({"assets":[{"type":"audio","file":"step.wav"}]}, root)
            self.assertEqual(result["assets"][0]["sha256"], hashlib.sha256(b"sample").hexdigest())

    def test_reject_escape(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                convert({"assets":[{"type":"audio","file":"../outside.wav"}]}, Path(directory))

    def test_material_warning(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "mat.json").write_text("{}")
            result = convert({"assets":[{"type":"material","file":"mat.json",
                "inputs":{"Roughness":0.4}}]}, root)
            self.assertEqual(result["assets"][0]["channels"]["roughness"], 0.4)
            self.assertTrue(result["warnings"])

if __name__ == "__main__":
    unittest.main()
