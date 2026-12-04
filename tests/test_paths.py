import tempfile
import unittest
from pathlib import Path

from usb_backup_heist.paths import validate_destination, validate_sources


class PathValidationTests(unittest.TestCase):
    def test_rejects_duplicate_sources(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / "Documents"
            folder.mkdir()
            with self.assertRaises(ValueError):
                validate_sources([folder, folder])

    def test_rejects_nested_sources(self):
        with tempfile.TemporaryDirectory() as temp:
            parent = Path(temp) / "Documents"
            child = parent / "Work"
            child.mkdir(parents=True)
            with self.assertRaises(ValueError):
                validate_sources([parent, child])

    def test_rejects_same_basename_sources(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            first = base / "one" / "Documents"
            second = base / "two" / "documents"
            first.mkdir(parents=True)
            second.mkdir(parents=True)
            with self.assertRaises(ValueError):
                validate_sources([first, second])

    def test_rejects_destination_that_contains_source(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "Documents"
            source.mkdir()
            with self.assertRaises(ValueError):
                validate_destination(base, [source])

    def test_accepts_separate_destination(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "Documents"
            destination = base / "USB"
            source.mkdir()
            destination.mkdir()
            self.assertEqual(validate_destination(destination, [source]), destination.resolve())


if __name__ == "__main__":
    unittest.main()
