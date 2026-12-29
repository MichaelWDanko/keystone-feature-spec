import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class VersionTests(unittest.TestCase):
    def test_published_examples_match_their_files(self):
        cases = {
            "SPEC.md": "examples/feature-spec/Leash.Walkers.Availability.md",
            "README.md": "examples/quickstart/feature-spec/Leash.Walkers.TimeOff.md",
        }
        for guide, example in cases.items():
            with self.subTest(guide=guide):
                self.assertIn("```markdown\n" + read(example) + "```", read(guide))

    def test_standalone_prompt_embeds_the_current_specification(self):
        self.assertTrue(read("agent-prompt.md").endswith("````markdown\n" + read("SPEC.md") + "````\n"))

    def test_version_is_semantic_and_matches_public_surfaces(self):
        version = read("VERSION").strip()
        self.assertRegex(version, r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
        self.assertEqual(read("README.md").splitlines()[2], f"**Keystone {version}**")
        self.assertEqual(read("SPEC.md").splitlines()[2], f"Version {version}")
        self.assertEqual(read("VERSIONING.md").splitlines()[2], f"The current contract is **{version}**.")
        self.assertTrue(read("agent-prompt.md").splitlines()[2].startswith(
            f"Set up this project with Keystone {version}. "
        ))
        current = re.findall(r"(?m)^## (.+)$", read("CHANGELOG.md"))[0]
        self.assertRegex(current, rf"^{re.escape(version)}(?: - \d{{4}}-\d{{2}}-\d{{2}})?$")

        for name in ("index.html", "specification.html", "specification.template.html"):
            with self.subTest(page=name):
                content = read("site/" + name)
                self.assertEqual(re.findall(r"<em>v([^<]+)</em>", content), [version])
                if name != "index.html":
                    self.assertIn(f"<strong>Version {version}.</strong>", content)


if __name__ == "__main__":
    unittest.main()
