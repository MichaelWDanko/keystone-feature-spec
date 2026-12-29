"""Acceptance coverage for the Keystone 1.0 command-line validators."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
VALIDATE = ROOT / "scripts" / "validate_feature_spec.py"
EXPLAIN = ROOT / "scripts" / "explain_feature_spec.py"
IMPACT = ROOT / "scripts" / "impact_feature_spec.py"


class ValidationCliTests(unittest.TestCase):
    def collection(self, files: dict[str, str]) -> Path:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        for filename, body in files.items():
            path = root / filename
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8")
        return root

    def run_tool(self, script: Path, root: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", str(script), str(root), *arguments],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    @staticmethod
    def document(name: str, requirement: str = "- A setting MUST persist.") -> str:
        return f"# {name}\n\n## Requirements\n\n{requirement}\n"

    def test_success_reports_source_counts_and_states(self) -> None:
        requirements = "\n".join(f"- Rule {index} MUST hold." for index in range(1, 31))
        related = "\n".join("- `Feature`" for _ in range(12))
        child = (
            "# Feature.Child\n\n## Requirements\n\n"
            + requirements
            + "\n\n## Exceptions\n\n### Legacy\n\n"
            "Source: `Feature`\nException: Child MAY vary.\nRationale: Compatibility.\n\n"
            "## Related specifications\n\n"
            + related
            + "\n"
        )
        root = self.collection({"Feature.md": self.document("Feature"), "Feature.Child.md": child})

        result = self.run_tool(VALIDATE, root)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2 active", result.stdout)
        self.assertIn("31 requirements", result.stdout)
        self.assertIn("1 exception", result.stdout)
        self.assertIn("12 related entries", result.stdout)

    def test_migration_is_read_only_and_reports_accepted_and_corrections(self) -> None:
        root = self.collection(
            {
                "Feature.md": self.document("Feature"),
                "Legacy.md": "# Legacy\n\n- Legacy MUST be migrated.\n",
            }
        )
        before = {path: path.read_bytes() for path in root.glob("*.md")}

        migration = self.run_tool(VALIDATE, root, "--migration")
        normal = self.run_tool(VALIDATE, root)

        self.assertEqual(migration.returncode, normal.returncode)
        self.assertEqual(migration.returncode, 1)
        self.assertIn("Accepted: Feature.md", migration.stdout)
        self.assertIn("Needs correction: Legacy.md", migration.stdout)
        self.assertEqual(before, {path: path.read_bytes() for path in root.glob("*.md")})

    def test_structural_errors_are_aggregated_and_sorted(self) -> None:
        root = self.collection(
            {
                "Zed.md": "# Wrong\n\n## Requirements\n\n- Missing heading MUST be fixed.\n",
                "Alpha.md": "# Alpha\n\n## Requirements\n\n- This has no keyword.\n",
                "Middle.md": "# Middle\n\n## Requirements ##\n\n- Wrong section MUST be fixed.\n",
            }
        )

        first = self.run_tool(VALIDATE, root)
        second = self.run_tool(VALIDATE, root)

        self.assertEqual(first.returncode, 1)
        self.assertEqual(first.stderr, second.stderr)
        lines = [line for line in first.stderr.splitlines() if line]
        locations = [re.search(r"error: (.*):(\d+):", line).groups() for line in lines]
        self.assertEqual(locations, sorted(locations, key=lambda item: (item[0], int(item[1]))))
        self.assertIn("Alpha.md", first.stderr)
        self.assertIn("Zed.md", first.stderr)
        self.assertIn("Middle.md", first.stderr)

    def test_unavailable_inputs_return_status_two_including_read_error(self) -> None:
        missing = self.run_tool(VALIDATE, Path(tempfile.gettempdir()) / "keystone-no-such-directory")
        self.assertEqual(missing.returncode, 2)

        spec = importlib.util.spec_from_file_location("validation_cli_module", VALIDATE)
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        output = io.StringIO()
        errors = io.StringIO()
        with tempfile.TemporaryDirectory() as directory, mock.patch.object(
            Path, "read_text", side_effect=OSError("simulated read failure")
        ), mock.patch.object(sys, "argv", [str(VALIDATE), directory]), contextlib.redirect_stdout(
            output
        ), contextlib.redirect_stderr(errors):
            (Path(directory) / "Feature.md").write_text("# Feature\n", encoding="utf-8")
            status = module.main()
        self.assertEqual(status, 2)
        self.assertIn("simulated read failure", errors.getvalue())

    def test_invalid_collection_prevents_partial_explain_and_impact_reports(self) -> None:
        root = self.collection(
            {
                "Feature.md": self.document("Feature"),
                "Feature.Child.md": self.document("Feature.Child"),
                "Zed.md": "# Zed\n\n## Requirements\n\n- Zed has no keyword.\n",
            }
        )
        explanation = self.run_tool(EXPLAIN, root, "Feature")
        impact = self.run_tool(IMPACT, root, "Feature")

        self.assertEqual(explanation.returncode, 1)
        self.assertEqual(impact.returncode, 1)
        self.assertEqual(explanation.stdout, "")
        self.assertEqual(impact.stdout, "")
        self.assertIn("Zed.md", explanation.stderr)
        self.assertIn("Zed.md", impact.stderr)

    def test_rejects_malformed_related_heading_and_bad_link(self) -> None:
        root = self.collection(
            {
                "Feature.md": self.document("Feature")
                + "\n## Related specifications ##\n\n- [bad](Missing.md)\n"
            }
        )
        result = self.run_tool(VALIDATE, root)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Related specifications", result.stderr)
        self.assertIn("Missing", result.stderr)

    def test_unsupported_headings_cannot_hide_references(self) -> None:
        for heading in ("## **Related specifications**", "##Related specifications",
                        "## Related Specifications", "  ## Related specifications"):
            with self.subTest(heading=heading):
                root = self.collection({
                    "Feature.md": self.document("Feature") + f"\n{heading}\n- `Missing`\n",
                })
                result = self.run_tool(VALIDATE, root)
                self.assertEqual(result.returncode, 1)
                self.assertIn("Feature.md:7:", result.stderr)

    def test_empty_unreadable_and_unavailable_inputs_never_yield_reports(self) -> None:
        root = self.collection({})
        for script in (VALIDATE, EXPLAIN, IMPACT):
            args = [] if script == VALIDATE else ["Feature"]
            for path, status in ((root, 1), (root / "missing", 2)):
                with self.subTest(script=script.name, path=path):
                    result = self.run_tool(script, path, *args)
                    self.assertEqual(result.returncode, status)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(str(path), result.stderr)

        (root / "Feature.md").write_bytes(b"# Feature\n\xff")
        (root / "Other.MD").write_text(self.document("Other"), encoding="utf-8")
        result = self.run_tool(VALIDATE, root, "--migration")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Feature.md:2: save the document as UTF-8", result.stderr)
        self.assertIn("Other.MD: use the lowercase .md extension", result.stderr)

    def test_misplaced_rule_names_the_section_that_ended_requirements(self) -> None:
        root = self.collection({
            "Feature.md": self.document("Feature") + "\n## Access\n\n## Travel\n- All MUST work.\n",
        })
        result = self.run_tool(VALIDATE, root)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Feature.md:10:", result.stderr)
        self.assertIn("## Access (line 7)", result.stderr)
        self.assertIn("## Travel (line 9)", result.stderr)

    def test_rejects_keywords_hidden_in_deep_markdown_destinations(self) -> None:
        root = self.collection(
            {
                "Feature.md": self.document(
                    "Feature", "- A value [link](https://example.test/p(a(b/MUST)))"
                )
            }
        )
        result = self.run_tool(VALIDATE, root)
        self.assertEqual(result.returncode, 1, result.stderr)

    def test_accepts_visible_keyword_with_complex_markdown_destination_and_wrapping(self) -> None:
        root = self.collection(
            {
                "Feature.md": self.document(
                    "Feature",
                    "- A value MUST be [linked](https://example.test/p(a(b/c)))\n"
                    "- A wrapped value\n  SHOULD remain valid.",
                )
            }
        )
        result = self.run_tool(VALIDATE, root)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_rejects_duplicate_todo_prefix_and_nested_collections(self) -> None:
        duplicate = self.collection({"TODO.TODO.Feature.md": self.document("Feature")})
        nested = self.collection({"nested/Feature.md": self.document("Feature")})

        duplicate_result = self.run_tool(VALIDATE, duplicate)
        nested_result = self.run_tool(VALIDATE, nested)

        self.assertEqual(duplicate_result.returncode, 1)
        self.assertIn("TODO.TODO", duplicate_result.stderr)
        self.assertEqual(nested_result.returncode, 1)
        self.assertIn("nested", nested_result.stderr)

    def test_rejects_symlink_without_following_outside_collection(self) -> None:
        with tempfile.TemporaryDirectory() as outside_directory:
            outside = Path(outside_directory) / "Outside.md"
            outside.write_text(self.document("Outside"), encoding="utf-8")
            root = self.collection({"Feature.md": self.document("Feature")})
            (root / "Feature.Link.md").symlink_to(outside)

            result = self.run_tool(VALIDATE, root)

        self.assertEqual(result.returncode, 1)
        self.assertIn("Feature.Link.md", result.stderr)
        self.assertNotIn("Outside MUST", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
