import tempfile
import unittest
from pathlib import Path

from usb_backup_heist.backup import run_backup


class BackupTests(unittest.TestCase):
    def test_copies_and_verifies_file_and_reports_progress(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "Documents"
            target = base / "USB"
            source.mkdir()
            target.mkdir()
            (source / "hello.txt").write_text("hello", encoding="utf-8")
            progress = []

            result = run_backup(
                [source],
                target,
                progress_callback=lambda current, total, path, status: progress.append(
                    (current, total, path.name, status)
                ),
                total_files=1,
            )

            copied = target / "Documents" / "hello.txt"
            self.assertEqual(result.copied, 1)
            self.assertEqual(result.errors, 0)
            self.assertEqual(copied.read_text(encoding="utf-8"), "hello")
            self.assertIsNotNone(result.report_path)
            self.assertTrue(result.report_path.exists())
            self.assertEqual(progress, [(1, 1, "hello.txt", "verified")])

    def test_never_overwrites_existing_file(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "Pictures"
            target = base / "USB"
            source.mkdir()
            target.mkdir()
            (source / "photo.txt").write_text("new", encoding="utf-8")
            out = target / "Pictures"
            out.mkdir()
            (out / "photo.txt").write_text("old", encoding="utf-8")

            result = run_backup([source], target)

            self.assertEqual(result.copied, 0)
            self.assertEqual(result.skipped, 1)
            self.assertEqual((out / "photo.txt").read_text(encoding="utf-8"), "old")

    def test_ignores_stale_temporary_file_and_uses_unique_temp(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "Documents"
            target = base / "USB"
            source.mkdir()
            target.mkdir()
            (source / "hello.txt").write_text("hello", encoding="utf-8")
            out = target / "Documents"
            out.mkdir()
            stale = out / "hello.txt.usb-backup-heist.tmp"
            stale.write_text("stale data", encoding="utf-8")

            result = run_backup([source], target)

            self.assertEqual(result.copied, 1)
            self.assertEqual(result.errors, 0)
            self.assertEqual((out / "hello.txt").read_text(encoding="utf-8"), "hello")
            self.assertEqual(stale.read_text(encoding="utf-8"), "stale data")
            # The pre-existing stale file must remain untouched; only newly
            # created hidden temporary files must be cleaned up.
            self.assertEqual(list(out.glob("*.usb-backup-heist.tmp")), [stale])
            self.assertFalse(any(out.glob(".*.usb-backup-heist.tmp")))

    def test_excludes_selected_file_and_nested_folder(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "Documents"
            target = base / "USB"
            (source / "private").mkdir(parents=True)
            target.mkdir()
            keep = source / "keep.txt"
            excluded_file = source / "secret.txt"
            excluded_folder_file = source / "private" / "note.txt"
            keep.write_text("keep", encoding="utf-8")
            excluded_file.write_text("secret", encoding="utf-8")
            excluded_folder_file.write_text("private", encoding="utf-8")

            result = run_backup(
                [source], target,
                excluded_paths=[excluded_file, source / "private"]
            )

            self.assertEqual(result.copied, 1)
            self.assertEqual(result.skipped, 1)
            self.assertTrue((target / "Documents" / "keep.txt").exists())
            self.assertFalse((target / "Documents" / "secret.txt").exists())
            self.assertFalse((target / "Documents" / "private").exists())
            report = result.report_path.read_text(encoding="utf-8")
            self.assertIn("SKIPPED (user excluded)", report)
            self.assertIn(f"EXCLUDED BY USER: {excluded_file.resolve()}", report)
            self.assertIn(f"EXCLUDED BY USER: {(source / 'private').resolve()}", report)

    def test_rejects_destination_inside_source(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "Documents"
            source.mkdir()
            destination = source / "backup"
            destination.mkdir()
            with self.assertRaises(ValueError):
                run_backup([source], destination)

    def test_rejects_destination_that_contains_source(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "Documents"
            source.mkdir()
            with self.assertRaises(ValueError):
                run_backup([source], base)


    def test_copy_error_is_reported_and_temporary_file_is_cleaned(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "Documents"
            target = base / "USB"
            source.mkdir()
            target.mkdir()
            (source / "broken.txt").write_text("data", encoding="utf-8")

            with patch("usb_backup_heist.backup.shutil.copy2", side_effect=OSError("simulated read error")):
                result = run_backup([source], target)

            output = target / "Documents"
            self.assertEqual(result.copied, 0)
            self.assertEqual(result.errors, 1)
            self.assertFalse(output.exists() and any(output.iterdir()))
            self.assertFalse(list(target.rglob("*.usb-backup-heist.tmp")))
            self.assertIsNotNone(result.report_path)
            self.assertIn("simulated read error", result.report_path.read_text(encoding="utf-8"))



    def test_excluded_file_reports_progress(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "Documents"
            target = base / "USB"
            source.mkdir()
            target.mkdir()
            excluded = source / "private.txt"
            excluded.write_text("private", encoding="utf-8")
            progress = []

            result = run_backup(
                [source], target,
                progress_callback=lambda current, total, path, status: progress.append(
                    (current, total, path.name, status)
                ),
                total_files=1,
                excluded_paths=[excluded],
            )

            self.assertEqual(result.copied, 0)
            self.assertEqual(result.skipped, 1)
            self.assertEqual(progress, [(0, 1, "private.txt", "skipped")])


    def test_progress_callback_error_does_not_interrupt_backup(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "Documents"
            target = base / "USB"
            source.mkdir()
            target.mkdir()
            (source / "hello.txt").write_text("hello", encoding="utf-8")

            def broken_callback(current, total, path, status):
                raise RuntimeError("simulated UI error")

            result = run_backup(
                [source], target,
                progress_callback=broken_callback,
                total_files=1,
            )

            copied = target / "Documents" / "hello.txt"
            self.assertEqual(result.copied, 1)
            self.assertEqual(result.errors, 1)
            self.assertEqual(copied.read_text(encoding="utf-8"), "hello")
            self.assertIsNotNone(result.report_path)
            report = result.report_path.read_text(encoding="utf-8")
            self.assertIn("simulated UI error", report)


    def test_publish_fallback_copies_without_overwriting(self):
        from unittest.mock import patch
        from usb_backup_heist.backup import _publish_without_overwrite

        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            temporary = base / "verified.tmp"
            target = base / "final.bin"
            temporary.write_bytes(b"verified payload")

            with patch("usb_backup_heist.backup.os.link", side_effect=OSError("hard links unavailable")):
                self.assertTrue(_publish_without_overwrite(temporary, target))

            self.assertEqual(target.read_bytes(), b"verified payload")
            self.assertFalse(temporary.exists())

    def test_publish_fallback_removes_partial_target_on_copy_error(self):
        from unittest.mock import patch
        from usb_backup_heist.backup import _publish_without_overwrite

        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            temporary = base / "verified.tmp"
            target = base / "final.bin"
            temporary.write_bytes(b"verified payload")

            with patch("usb_backup_heist.backup.os.link", side_effect=OSError("hard links unavailable")):
                with patch("usb_backup_heist.backup.shutil.copyfileobj", side_effect=OSError("simulated disconnect")):
                    with self.assertRaisesRegex(OSError, "simulated disconnect"):
                        _publish_without_overwrite(temporary, target)

            self.assertFalse(target.exists())
            self.assertTrue(temporary.exists())

    def test_publish_never_replaces_existing_target_when_link_fallback_used(self):
        from unittest.mock import patch
        from usb_backup_heist.backup import _publish_without_overwrite

        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            temporary = base / "verified.tmp"
            target = base / "final.bin"
            temporary.write_bytes(b"new payload")
            target.write_bytes(b"original payload")

            with patch("usb_backup_heist.backup.os.link", side_effect=OSError("hard links unavailable")):
                self.assertFalse(_publish_without_overwrite(temporary, target))

            self.assertEqual(target.read_bytes(), b"original payload")
            self.assertFalse(temporary.exists())


    def test_destination_disconnect_stops_remaining_files(self):
        from unittest.mock import patch
        from usb_backup_heist.backup import sha256_file as real_sha256_file
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "Documents"
            target = base / "USB"
            source.mkdir()
            target.mkdir()
            (source / "a.txt").write_text("a", encoding="utf-8")
            (source / "b.txt").write_text("b", encoding="utf-8")

            calls = {"count": 0}

            def disconnect_after_first_verified_file(path):
                digest = real_sha256_file(path)
                calls["count"] += 1
                # Calls 1-3 hash source, temporary file and published target.
                if calls["count"] == 3:
                    import shutil
                    shutil.rmtree(target)
                return digest

            with patch("usb_backup_heist.backup.sha256_file", side_effect=disconnect_after_first_verified_file):
                result = run_backup([source], target)

            self.assertTrue(result.destination_lost)
            self.assertEqual(result.copied, 1)
            self.assertEqual(calls["count"], 3)
            self.assertIsNone(result.report_path)


if __name__ == "__main__":
    unittest.main()
