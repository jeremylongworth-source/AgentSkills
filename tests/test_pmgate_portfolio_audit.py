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

    def test_agent_agriculture_absolute_same_repo_policy_links(self):
        paths = set(audit.BASE.values())
        readme = "\n".join(
            f"[Policy](https://github.com/{audit.OWNER}/AgentAgriculture/blob/main/{path})"
            for path in ("LICENSE", "CONTRIBUTING.md", "SECURITY.md", "CODE_OF_CONDUCT.md", "CHANGELOG.md")
        ) + f"\n[Sponsor]({audit.SPONSOR})\n[Website]({audit.WEBSITE}/)"
        self.assertEqual(audit.assess("AgentAgriculture", paths, readme, self.funding), [])

    def test_other_repository_absolute_links_are_not_accepted(self):
        readme = self.readme.replace(
            "CODE_OF_CONDUCT.md",
            "https://github.com/example/other/blob/main/CODE_OF_CONDUCT.md"
        )
        self.assertFalse(audit.readme_links_to(readme, "CODE_OF_CONDUCT.md"))


if __name__ == "__main__":
    unittest.main()
