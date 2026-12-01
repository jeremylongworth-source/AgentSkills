import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("audit", Path(__file__).resolve().parents[1] / "scripts" / "pmgate-portfolio-audit.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class PortfolioAuditTests(unittest.TestCase):
    def setUp(self):
        self.readme = "\n".join(f"[Policy]({audit.BASE[k]})" for k in
                                ("license", "contributing", "security", "conduct", "changelog"))
        self.readme += "\n[Sponsor](" + audit.SPONSOR + ")\n[Website](" + audit.WEBSITE + "/)"
        self.funding = "github: " + audit.OWNER + "\n"

    def test_canonical_baseline(self):
        self.assertEqual(audit.assess("Flux", set(audit.BASE.values()), self.readme, self.funding), [])

    def test_specialized_equivalents(self):
        for name in audit.EQUIVALENTS:
            with self.subTest(name=name):
                self.assertEqual(audit.assess(name, set(audit.required(name).values()), self.readme, self.funding), [])

    def test_missing_file_and_funding(self):
        paths = set(audit.BASE.values()) - {"SECURITY.md"}
        self.assertEqual(len(audit.assess("NewRepo", paths, self.readme, "github: other\n")), 2)

    def test_wrong_sponsor_and_duplicate_funding(self):
        readme = self.readme.replace(audit.SPONSOR, audit.SPONSOR + "-other")
        self.assertEqual(len(audit.assess("Flux", set(audit.BASE.values()), readme, self.funding * 2)), 2)

    def test_new_repositories_get_canonical_requirements(self):
        self.assertEqual(audit.required("NewProject"), audit.BASE)


if __name__ == "__main__":
    unittest.main()
