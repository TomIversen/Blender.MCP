"""Exercise frame cleanup exclusively in a disposable directory."""
from contextlib import redirect_stdout
from io import StringIO
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import fcntl
import unittest

from pathlib import Path
from frames import run


class FrameTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.a = self.make("rally", "blend", "a")
        self.b = self.make("rally", "mp4", "b")
        self.c = self.make("lake", "blend", "c")

    def make(self, scene, kind, letter):
        folder = self.root / scene / kind / (letter * 64)[:64]
        folder.mkdir(parents=True)
        (folder / ".lock").touch()
        (folder / "sequence.json").write_text('{"count": 1}')
        frame = folder / "000001.png"
        frame.write_bytes(b"test")
        return frame

    def invoke(self, **options):
        args = dict(scene=None, source=None, hash=None, clean=True, all=False, usage=False, apply=None)
        args.update(options)
        out = StringIO()
        with redirect_stdout(out):
            run(SimpleNamespace(**args), self.root)
        return out.getvalue().strip().split("PLAN=")[-1]

    def test_scope(self):
        with self.assertRaises(SystemExit):
            self.invoke()
        token = self.invoke(scene="rally", source="mp4")
        self.assertTrue(self.b.exists())
        self.invoke(scene="rally", source="mp4", apply=token)
        self.assertTrue(self.a.exists() and self.c.exists())
        self.assertFalse(self.b.exists())
        self.assertTrue((self.b.parent / "sequence.json").exists())

    def test_changed_and_busy(self):
        token = self.invoke(all=True)
        self.b.write_bytes(b"changed size")
        with self.assertRaises(SystemExit):
            self.invoke(all=True, apply=token)
        self.assertTrue(self.a.exists() and self.b.exists())
        with (self.a.parent / ".lock").open() as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.invoke(all=True, apply=self.invoke(all=True))
            self.assertTrue(self.a.exists())
            self.assertFalse(self.b.exists() or self.c.exists())

    def test_hash_and_unrelated_files(self):
        self.make("rally", "blend", "a"*63+"b")
        with self.assertRaises(SystemExit):
            self.invoke(scene="rally", hash="aaaaaaaa")
        link = self.a.parent / "000002.png"
        link.symlink_to(self.c)
        extra = self.a.parent / "cover.png"
        extra.touch()
        scope = dict(scene="rally", hash="a"*64)
        self.invoke(**scope, apply=self.invoke(**scope))
        self.assertTrue(link.is_symlink() and self.c.exists() and extra.exists())
        self.assertFalse(self.a.exists())


if __name__ == "__main__":
    unittest.main()
