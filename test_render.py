import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from render import read_cues, DURATION
import film


class SceneTests(unittest.TestCase):
    def test_shots(self):
        film.cues = read_cues(Path("captions.json"))
        self.assertEqual(film.cues[-1][0], DURATION)
        for t in film.cuts[:-1]:
            image = film.frame(round(t * 30))
            self.assertEqual(image.size, (720, 1280))
            self.assertGreater(len(image.getcolors(1000000)), 50)
        self.assertLess(film.frame(1037).convert("L").getextrema()[1], 55)

    def test_invalid_time(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "bad.json"
            path.write_text('[[0, 36, "one", "two"]]')
            with self.assertRaises(ValueError):
                read_cues(path)
