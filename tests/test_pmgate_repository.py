import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("publishing", Path(__file__).resolve().parents[1] / "scripts" / "pmgate-repository.py")
publishing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publishing)


class PublishingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.output = contextlib.redirect_stdout(io.StringIO())
        self.output.__enter__()
        self.addCleanup(self.output.__exit__, None, None, None)

    def test_preview_no_writes(self):
        publishing.scaffold(self.root, "Example")
        self.assertEqual(list(self.root.iterdir()), [])

    def test_apply_preserves_existing_and_requires_license(self):
        readme = self.root / "README.md"
        readme.write_text("existing", encoding="utf-8")
        publishing.scaffold(self.root, "Example", apply=True)
        publishing.scaffold(self.root, "Example", apply=True)
        self.assertEqual(readme.read_text(), "existing")
        self.assertFalse((self.root / "LICENSE").exists())
        self.assertIn("Missing: LICENSE", publishing.check(self.root))

    def test_complete_and_wrong_funding(self):
        license_file = self.root / "approved-license.txt"
        license_file.write_text("Test license fixture only.", encoding="utf-8")
        publishing.scaffold(self.root, "Example", license_file, True)
        self.assertTrue(any("Unresolved" in e for e in publishing.check(self.root)))
        for name in publishing.FILES:
            path = self.root / name
            text = path.read_text(encoding="utf-8")
            text = publishing.re.sub(r"\{\{PMGATE_TODO:[^}]+\}\}", "Reviewed fixture.", text)
            path.write_text(text, encoding="utf-8")
        self.assertEqual(publishing.check(self.root), [])
        funding = self.root / ".github/FUNDING.yml"
        funding.write_text("github: wrong-account\n", encoding="utf-8")
        self.assertTrue(any("Funding must" in e for e in publishing.check(self.root)))
        funding.write_text("github: jeremylongworth-source\ngithub: jeremylongworth-source\n", encoding="utf-8")
        self.assertTrue(any("Funding must" in e for e in publishing.check(self.root)))

    def test_symlink_rejected_before_writes(self):
        with tempfile.TemporaryDirectory() as outside:
            try:
                (self.root / ".github").symlink_to(outside, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("Symlink creation unavailable.")
            with self.assertRaises(ValueError):
                publishing.scaffold(self.root, "Example", apply=True)
            self.assertFalse((self.root / "README.md").exists())
            self.assertEqual(list(Path(outside).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
