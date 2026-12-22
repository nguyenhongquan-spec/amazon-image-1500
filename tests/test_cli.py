import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image, ImageChops

CLI = Path(__file__).resolve().parents[1] / "skills/amazon-image-1500/scripts/amazon_image.py"


class TestCLI(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.photo = self.root / "photos"
        self.photo.mkdir()
        self.out = self.root / "ready"

    def cli(self, *args, expected=0, output=None):
        proc = subprocess.run(
            [sys.executable, str(CLI), *(str(x) for x in args), "--output-dir", str(output or self.out)],
            capture_output=True, text=True, check=False
        )
        self.assertEqual(proc.returncode, expected, proc.stderr + proc.stdout)
        return json.loads(proc.stdout) if proc.stdout else proc.stderr

    def test_main_cutout_preserves_ratio_white_and_source(self):
        p = self.photo / "Cutout with spaces.png"
        img = Image.new("RGBA", (1200, 900))
        img.paste((28, 90, 155, 255), (100, 200, 1100, 700))
        img.save(p)
        original = p.read_bytes()
        report = self.cli(p, "--mode", "main", "--format", "png", "--report")
        self.assertEqual(report["results"][0]["placed_size"], [1320, 660])
        self.assertEqual(json.loads((self.out / "amazon-image-report.json").read_text()), report)
        with Image.open(report["results"][0]["output"]) as result:
            self.assertEqual((result.size, result.mode), ((1500, 1500), "RGB"))
            self.assertEqual(result.getpixel((0, 0)), (255, 255, 255))
            self.assertEqual(result.getpixel((750, 750)), (28, 90, 155))
            self.assertEqual(ImageChops.difference(result, Image.new("RGB", result.size, "white")).getbbox(),
                             (90, 420, 1410, 1080))
            self.assertTrue(result.info.get("icc_profile"))
        self.assertEqual(p.read_bytes(), original)

    def test_opaque_white_main_and_complex_background(self):
        img = Image.new("RGB", (1800, 1200), "white")
        img.paste((0, 90, 160), (250, 250, 1550, 950))
        img.save(self.photo / "white.png")
        Image.new("RGB", (800, 500), "navy").save(self.photo / "complex.png")
        result = self.cli(self.photo, "--mode", "main", expected=1)
        self.assertEqual((result["exported"], result["skipped"]), (1, 1))
        rows = {Path(row["source"]).stem: row for row in result["results"]}
        self.assertEqual(rows["white"]["placed_size"][0], 1320)
        self.assertIn("transparent cutout", rows["complex"]["reason"])

    def test_secondary_no_crop_and_exif_rotation(self):
        img = Image.new("RGB", (1600, 800), "red")
        img.paste((40, 80, 190), (0, 0, 200, 200))
        exif = img.getexif()
        exif[274] = 6
        img.save(self.photo / "rotate.jpg", exif=exif)
        row = self.cli(self.photo)["results"][0]
        self.assertEqual(row["input_size"], [800, 1600])
        self.assertEqual(row["placed_size"], [750, 1500])
        with Image.open(row["output"]) as result:
            self.assertEqual(result.format, "JPEG")
            self.assertEqual(result.getpixel((0, 0)), (255, 255, 255))
            self.assertGreater(result.getpixel((1000, 50))[2], 140)
            self.assertNotIn(274, result.getexif())

    def test_collisions_and_output_subfolder(self):
        nested = self.photo / "A"
        nested.mkdir()
        for path in (self.photo / "same.png", nested / "same.jpg"):
            Image.new("RGB", (1600, 800), "blue").save(path)
        inside = self.photo / "exports"
        inside.mkdir()
        old = inside / "same_1500.jpg"
        old.write_bytes(b"leave me")
        result = self.cli(self.photo, "--recursive", output=inside)
        names = {Path(row["output"]).name for row in result["results"]}
        self.assertEqual(names, {"same_1500_2.jpg", "same_1500_3.jpg"})
        self.assertEqual(old.read_bytes(), b"leave me")

    def test_corrupt_and_fully_transparent(self):
        (self.photo / "bad.png").write_bytes(b"not an image")
        Image.new("RGBA", (160, 80)).save(self.photo / "blank.png")
        result = self.cli(self.photo, expected=1)
        self.assertEqual((result["exported"], result["skipped"]), (0, 2))

    def test_reject_output_same_as_input(self):
        stderr = self.cli(self.photo, output=self.photo, expected=2)
        self.assertIn("Keep the output directory separate", stderr)


if __name__ == "__main__":
    unittest.main()
