from __future__ import annotations

import contextlib
import importlib.util
import io
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "explain_feature_spec.py"
SCRIPTS = SCRIPT.parent
sys.path.insert(0, str(SCRIPTS))
SPEC = importlib.util.spec_from_file_location("explain_feature_spec", SCRIPT)
assert SPEC and SPEC.loader
explainer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(explainer)


class ExplainerTests(unittest.TestCase):
    def write(self, root: Path, filename: str, heading: str, body: str = "") -> None:
        (root / filename).write_text(
            f"# {heading}\n\n## Requirements\n\n- {body}\n",
            encoding="utf-8",
        )

    def test_explains_active_parent_chain_and_related_specification(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "Leash.md", "Leash", "Leash MUST protect users.")
            self.write(
                root,
                "Leash.Walkers.md",
                "Leash.Walkers",
                "Walkers MUST have profiles.",
            )
            self.write(root, "Leash.Walks.md", "Leash.Walks", "Walks MUST be visible.")
            (root / "Leash.Walkers.Availability.md").write_text(
                "# Leash.Walkers.Availability\n\n"
                "## Requirements\n\n"
                "- Availability MUST be current.\n\n"
                "## Exceptions\n\n"
                "### Capacity hold\n\n"
                "Source: `Leash.Walkers`\n\n"
                "Exception: Leash MAY pause new requests.\n\n"
                "Rationale: A walker cannot be overbooked.\n\n"
                "## Related specifications\n\n"
                "- `Leash.Walks`\n",
                encoding="utf-8",
            )

            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = explainer.explain(
                    root, "Leash.Walkers.Availability", todo=False
                )

            self.assertEqual(result, 0)
            report = output.getvalue()
            self.assertLess(
                report.index("- Leash (active)"),
                report.index("- Leash.Walkers (active)"),
            )
            self.assertIn("- Leash.Walks (active)", report)
            self.assertIn("- Leash MUST protect users.", report)
            self.assertIn("[Leash.md:5]", report)
            self.assertIn("- Availability MUST be current.", report)
            self.assertIn("[Leash.Walkers.Availability.md:5]", report)
            self.assertIn("Declared exceptions", report)
            self.assertIn("Source: `Leash.Walkers`", report)
            self.assertIn("[Leash.Walkers.Availability.md:11]", report)
            self.assertIn("[Leash.Walkers.Availability.md:19]", report)
            self.assertIn("This report resolves document structure.", report)

    def test_explains_matching_active_and_todo_documents_separately(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "Leash.md", "Leash", "Leash MUST protect users.")
            self.write(
                root,
                "Leash.Walkers.Scheduling.md",
                "Leash.Walkers.Scheduling",
                "A walker MUST set one unavailable date.",
            )
            self.write(
                root,
                "TODO.Leash.Walkers.Scheduling.md",
                "Leash.Walkers.Scheduling",
                "A walker MUST set recurring hours.",
            )

            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = explainer.explain(
                    root, "Leash.Walkers.Scheduling", todo=True
                )

            self.assertEqual(result, 0)
            report = output.getvalue()
            self.assertIn("- Leash.Walkers.Scheduling (active)", report)
            self.assertIn("- TODO.Leash.Walkers.Scheduling (TODO)", report)
            active_start = report.index("Effective active requirements")
            todo_start = report.index("Intended TODO requirements")
            self.assertLess(
                report.index("A walker MUST set one unavailable date.", active_start),
                todo_start,
            )
            self.assertGreater(
                report.index("A walker MUST set recurring hours.", todo_start),
                todo_start,
            )

    def test_missing_target_reports_active_parent_context_on_stderr(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "Leash.md", "Leash", "Leash MUST protect users.")
            self.write(root, "Leash.Walkers.md", "Leash.Walkers", "Walkers MUST have profiles.")
            errors, output = io.StringIO(), io.StringIO()
            with contextlib.redirect_stderr(errors), contextlib.redirect_stdout(output):
                result = explainer.explain(root, "Leash.Walkers.Missing", todo=False)
            self.assertEqual(result, 2)
            self.assertIn("no active specification found", errors.getvalue())
            self.assertIn("Existing active parents", errors.getvalue())
            self.assertIn("Leash.Walkers", errors.getvalue())
            self.assertEqual(output.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
