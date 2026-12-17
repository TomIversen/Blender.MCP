"""Offline tests for the updater. Run inside WSL with python3 docker/test_update.py."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import update


class UpdateTests(unittest.TestCase):
    def test_stable_numeric_patches(self):
        names = ["5.2.9", "5.2.10", "5.2.11-rc", "5.3.0", "6.0.0"]
        index = "".join(f'href="blender-{name}-linux-x64.tar.xz"' for name in names)
        self.assertEqual(update.latest(index), "5.2.10")

    def test_reject_other_archive(self):
        with patch.object(update, "fetch", return_value="a"*64 + "  blender-5.2.7-windows-x64.zip"):
            with self.assertRaises(ValueError):
                update.checksum("5.2.7")

    def test_failed_test_and_rollback(self):
        original = update.CONFIG.read_text()
        current = update.pin(original)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "docker-compose.yml"
            path.write_text(original)
            with (patch.object(update, "CONFIG", path),
                  patch.object(update, "fetch", return_value='href="blender-5.2.999-linux-x64.tar.xz"'),
                  patch.object(update, "checksum", return_value="a"*64),
                  patch.object(update.subprocess, "run"),
                  patch.object(update, "validate") as validate):
                validate.side_effect = RuntimeError("Simulated GPU failure")
                with self.assertRaises(RuntimeError):
                    update.change("update")
                self.assertEqual(path.read_text(), original)
                validate.side_effect = None
                update.change("update")
                self.assertEqual(update.pin(path.read_text()), ("5.2.999", "a"*64))
                update.change("rollback")
                self.assertEqual(update.pin(path.read_text()), current)


if __name__ == "__main__":
    unittest.main()
