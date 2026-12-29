from __future__ import annotations

import contextlib
import importlib.util
import io
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "impact_feature_spec.py"
SCRIPTS = SCRIPT.parent
sys.path.insert(0, str(SCRIPTS))
SPEC = importlib.util.spec_from_file_location("impact_feature_spec", SCRIPT)
assert SPEC and SPEC.loader
impact_module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(impact_module)


class ImpactTests(unittest.TestCase):
    def write(self, root: Path, filename: str, heading: str, text: str = "Thing MUST work.") -> None:
        (root / filename).write_text(f"# {heading}\n\n## Requirements\n\n- {text}\n", encoding="utf-8")

    def test_finds_segment_descendants_and_direct_reasons(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "Base.md", "Base")
            self.write(root, "Base.Child.md", "Base.Child")
            self.write(root, "Base.Child.Deep.md", "Base.Child.Deep")
            self.write(root, "BaseOther.md", "BaseOther")
            (root / "Base.Child.md").write_text(
                "# Base.Child\n\n## Requirements\n\n- Child MUST work.\n\n"
                "## Related specifications\n\n- `Base` because inheritance.\n",
                encoding="utf-8",
            )
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = impact_module.impact(root, "Base")
            self.assertEqual(result, 0)
            report = output.getvalue()
            self.assertIn("Base.Child (active)", report)
            self.assertIn("Base.Child.Deep (active)", report)
            self.assertNotIn("BaseOther (active)", report)
            self.assertIn("Direct related references", report)

    def test_valid_empty_result_is_explicit(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "Solo.md", "Solo")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = impact_module.impact(root, "Solo")
            self.assertEqual(result, 0)
            self.assertIn("No structural dependents found.", output.getvalue())

    def test_todo_lookup_does_not_fall_back_to_active(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "Solo.md", "Solo")
            errors = io.StringIO()
            with contextlib.redirect_stderr(errors):
                result = impact_module.impact(root, "Solo", todo=True)
            self.assertEqual(result, 2)
            self.assertIn("no TODO document", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
