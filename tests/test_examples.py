"""Conformance checks for the published Keystone examples."""

from __future__ import annotations

import contextlib
import io
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))


import explain_feature_spec as explainer
import impact_feature_spec as impact
import validate_feature_spec as validator


class PublishedExampleTests(unittest.TestCase):
    examples = ROOT / "examples" / "feature-spec"

    def test_quickstart_is_a_complete_one_file_collection(self) -> None:
        root = ROOT / "examples" / "quickstart" / "feature-spec"
        documents, status = validator.load_for_command(root)

        self.assertEqual(status, 0)
        self.assertEqual(list(documents), ["Leash.Walkers.TimeOff"])
        rules = documents["Leash.Walkers.TimeOff"].requirements
        self.assertEqual([rule.line for rule in rules], [5, 6])
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = explainer.explain(root, "Leash.Walkers.TimeOff")
        self.assertEqual(status, 0)
        for rule in rules:
            self.assertEqual(output.getvalue().count(rule.text), 1)

    def test_invalid_example_reports_all_structural_failures_without_success(self) -> None:
        root = ROOT / "examples" / "invalid" / "feature-spec"
        command_errors = io.StringIO()
        with contextlib.redirect_stderr(command_errors):
            documents, status = validator.load_for_command(root)

        self.assertEqual(status, 1)
        self.assertEqual(documents, {})
        self.assertIn("misplaced requirement", command_errors.getvalue())
        self.assertIn("unknown related specification", command_errors.getvalue())

        for location in (
            "Leash.md:7:", "Leash.md:9:", "Leash.Walkers.md:5:", "Leash.Walkers.md:9:",
            "Leash.Walks.md:9:", "Leash.Walks.md:11:", "Leash.Walks.md:17:",
        ):
            self.assertIn(location, command_errors.getvalue())
        for report in (explainer.explain, impact.impact):
            output, errors = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
                status = report(root, "Leash")
            self.assertEqual(status, 1)
            self.assertEqual(output.getvalue(), "")
            self.assertEqual(errors.getvalue(), command_errors.getvalue())

    def test_active_explanation_preserves_parent_order_exception_and_direct_reference(self) -> None:
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = explainer.explain(self.examples, "Leash.Walkers.Availability", todo=False)

        report = output.getvalue()
        self.assertEqual(result, 0)
        self.assertLess(report.index("- Leash (active)"), report.index("- Leash.Walkers (active)"))
        self.assertLess(
            report.index("- Leash.Walkers (active)"),
            report.index("- Leash.Walkers.Availability (active)"),
        )
        self.assertIn("Daily capacity can pause new requests", report)
        self.assertIn("Source: `Leash.Walkers`", report)
        self.assertIn("- Leash.Walks (active)", report)
        self.assertIn("This report resolves document structure.", report)

    def test_todo_explanation_separates_current_and_proposed_rules(self) -> None:
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = explainer.explain(self.examples, "Leash.Walkers.Scheduling", todo=True)

        report = output.getvalue()
        self.assertEqual(result, 0)
        active_end = report.index("Intended TODO requirements")
        self.assertIn("- Leash.Walkers (active)", report)
        self.assertIn("- TODO.Leash.Walkers.Scheduling (TODO)", report)
        self.assertLess(report.index("A walker profile MUST identify"), active_end)
        self.assertGreater(report.index("A walker MUST be able to define recurring", active_end), active_end)

    def test_impact_reports_active_descendants_exception_and_todo_context(self) -> None:
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = impact.impact(self.examples, "Leash.Walkers")

        report = output.getvalue()
        self.assertEqual(result, 0)
        self.assertIn("Leash.Walkers.Availability (active)", report)
        self.assertIn("Leash.Walkers.TimeOff (active)", report)
        self.assertIn("TODO.Leash.Walkers.Scheduling (TODO)", report)
        self.assertIn("Declared exceptions citing target", report)
        self.assertIn("Direct related references", report)
        self.assertIn("Leash.Walks (active) -> Leash.Walkers", report)

    def test_root_keystone_collection_validates_with_published_counts(self) -> None:
        documents, errors = validator.validate_collection(ROOT / "feature-spec")

        self.assertEqual(errors, [])
        self.assertEqual(len(documents), 9)
        self.assertEqual(sum(len(document.requirements) for document in documents.values()), 90)
        self.assertEqual(sum(len(document.exceptions) for document in documents.values()), 0)
        self.assertEqual(sum(len(document.related) for document in documents.values()), 15)


if __name__ == "__main__":
    unittest.main()
