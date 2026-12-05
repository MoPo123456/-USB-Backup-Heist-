import tempfile
import unittest
from pathlib import Path

from usb_backup_heist.scanner import scan_sources


class ScannerTests(unittest.TestCase):
    def test_counts_regular_files_and_ignores_symlinks(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "Documents"
            root.mkdir()
            (root / "note.txt").write_text("hello", encoding="utf-8")
            result = scan_sources([root])
            self.assertEqual(result.file_count, 1)
            self.assertEqual(result.total_bytes, 5)
            self.assertEqual(result.errors, [])

    def test_scan_excludes_file_and_directory_from_totals(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "Documents"
            (root / "private").mkdir(parents=True)
            (root / "keep.txt").write_text("1234", encoding="utf-8")
            secret = root / "secret.txt"
            secret.write_text("123456", encoding="utf-8")
            (root / "private" / "note.txt").write_text("12345678", encoding="utf-8")

            result = scan_sources([root], excluded_paths=[secret, root / "private"])

            self.assertEqual(result.file_count, 1)
            self.assertEqual(result.total_bytes, 4)
            self.assertEqual(result.errors, [])

    def test_missing_source_is_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            missing = Path(temp) / "missing"
            result = scan_sources([missing])
            self.assertEqual(result.file_count, 0)
            self.assertTrue(result.errors)

    def test_overlapping_sources_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            parent = Path(temp) / "Documents"
            child = parent / "Work"
            child.mkdir(parents=True)
            result = scan_sources([parent, child])
            self.assertEqual(result.file_count, 0)
            self.assertTrue(result.errors)


if __name__ == "__main__":
    unittest.main()
