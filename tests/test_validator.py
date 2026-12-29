from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "validate_feature_spec.py"
SPEC = importlib.util.spec_from_file_location("validate_feature_spec", SCRIPT)
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = validator
SPEC.loader.exec_module(validator)


class ValidatorTests(unittest.TestCase):
    def test_keystone_validates_its_own_requirements(self) -> None:
        root = SCRIPT.parents[1] / "feature-spec"
        documents, errors = validator.validate_collection(root)
        self.assertEqual(errors, [])
        for name in (
            "Keystone", "Keystone.State", "Keystone.Format", "Keystone.Adoption",
            "Keystone.Publication", "Keystone.Tools", "Keystone.Tools.Validation",
            "Keystone.Tools.Impact", "Keystone.Tools.Explanation",
        ):
            self.assertIn(name, documents)
            self.assertFalse(documents[name].is_todo)

    def write(self, root: Path, name: str, body: str = "") -> None:
        (root / f"{name}.md").write_text(
            f"# {name}\n\n## Requirements\n\n- Settings MUST persist.\n{body}",
            encoding="utf-8",
        )

    def test_resolves_all_namespace_ancestors(self) -> None:
        self.assertEqual(
            validator.ancestors("Settings.Accounts.Removal"),
            ["Settings", "Settings.Accounts"],
        )

    def test_accepts_existing_parent_as_exception_source(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "Settings")
            self.write(
                root,
                "Settings.Accounts",
                "\n## Exceptions\n\n### Secret field\n\nSource: `Settings`\n"
                "Exception: Accounts MAY forget temporary values.\n"
                "Rationale: They apply to one session.\n",
            )
            documents, errors = validator.validate_collection(root)
            self.assertEqual(errors, [])

    def test_rejects_sibling_as_exception_source(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "Settings")
            self.write(root, "Settings.General")
            self.write(
                root,
                "Settings.Accounts",
                "\n## Exceptions\n\n### Invalid source\n\n"
                "Source: `Settings.General`\nException: Accounts MAY expire.\n"
                "Rationale: A user requested it.\n",
            )
            documents, errors = validator.validate_collection(root)
            self.assertTrue(
                any("applicable existing namespace parent" in error.message for error in errors)
            )

    def test_accepts_todo_document_with_target_name_heading(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "TODO.Settings.Accounts.md"
            path.write_text(
                "# Settings.Accounts\n\n## Requirements\n\n"
                "- Accounts MUST be validated.\n",
                encoding="utf-8",
            )
            documents, errors = validator.validate_collection(root)
            self.assertEqual(errors, [])
            self.assertEqual(documents["TODO.Settings.Accounts"].name, "Settings.Accounts")
            self.assertTrue(documents["TODO.Settings.Accounts"].is_todo)

    def test_allows_active_and_todo_documents_for_same_target(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "Settings.Accounts")
            (root / "TODO.Settings.Accounts.md").write_text(
                "# Settings.Accounts\n\n## Requirements\n\n"
                "- Accounts MUST support pausing.\n",
                encoding="utf-8",
            )
            documents, errors = validator.validate_collection(root)
            self.assertEqual(errors, [])
            self.assertEqual(
                set(documents), {"Settings.Accounts", "TODO.Settings.Accounts"}
            )

    def test_todo_exception_can_reference_todo_parent(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "TODO.Settings.md").write_text(
                "# Settings\n\n## Requirements\n\n- Settings MUST persist.\n",
                encoding="utf-8",
            )
            (root / "TODO.Settings.Accounts.md").write_text(
                "# Settings.Accounts\n\n## Requirements\n\n- Accounts MUST have a name.\n"
                "\n## Exceptions\n\n### Temporary accounts\n\n"
                "Source: `TODO.Settings`\n\nException: Temporary accounts MAY expire.\n\n"
                "Rationale: Their owner chose a limited lifetime.\n",
                encoding="utf-8",
            )
            documents, errors = validator.validate_collection(root)
            self.assertEqual(errors, [])

    def test_active_specification_cannot_reference_todo_document(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "Settings")
            (root / "TODO.Settings.Accounts.md").write_text(
                "# Settings.Accounts\n\n## Requirements\n\n- Accounts MAY expire.\n",
                encoding="utf-8",
            )
            self.write(
                root,
                "Settings.General",
                "\n## Related specifications\n\n- `TODO.Settings.Accounts`\n",
            )
            documents, errors = validator.validate_collection(root)
            self.assertTrue(any("must not depend on TODO" in error.message for error in errors))

    def test_active_exception_cannot_reference_todo_parent(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "Settings")
            (root / "TODO.Settings.md").write_text(
                "# Settings\n\n## Requirements\n\n- Settings MUST persist.\n",
                encoding="utf-8",
            )
            self.write(
                root,
                "Settings.Accounts",
                "\n## Exceptions\n\n### Invalid TODO source\n\n"
                "Source: `TODO.Settings`\nException: Accounts MAY expire.\n"
                "Rationale: A user requested it.\n",
            )
            documents, errors = validator.validate_collection(root)
            self.assertTrue(
                any("applicable existing namespace parent" in error.message for error in errors)
            )

    def test_rejects_unknown_related_specification(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "Settings",
                "\n## Related specifications\n\n- `Missing.Specification`\n",
            )
            documents, errors = validator.validate_collection(root)
            self.assertTrue(any("unknown related specification" in error.message for error in errors))

    def test_duplicate_fields_are_local_to_their_exception(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "Settings")
            self.write(
                root,
                "Settings.Accounts",
                "\n## Exceptions\n### Temporary\nSource: `Settings`\n"
                "Exception: Temporary values MAY expire.\nRationale: Privacy.\n"
                "Rationale: Duplicate.\n### Second\nSource: `Settings`\n"
                "Exception: \nRationale: No exception supplied.\n",
            )
            _, errors = validator.validate_collection(root)
            self.assertEqual(len(errors), 2, errors)
            self.assertIn("Temporary: duplicate Rationale", errors[0].message)
            self.assertIn("first declared on line 11", errors[0].message)
            self.assertIn("Second: provide a nonempty Exception:", errors[1].message)

    def test_reserved_sections_cannot_repeat(self) -> None:
        for heading in ("Exceptions", "Related specifications"):
            with self.subTest(heading=heading), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.write(root, "Settings", f"## {heading}\n## {heading}\n")
                _, errors = validator.validate_collection(root)
                self.assertTrue(any(f"duplicate ## {heading}" in e.message for e in errors), errors)

    def test_keywords_may_touch_punctuation_but_not_appear_only_in_code(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "Settings",
                "- This setting is REQUIRED.\n- Users MAY, with consent, export.\n"
                "- The word `MUST` is code.\n- [Label](https://example.test/MAY).\n"
                "## Notes\n- `SHOULD` is an example.\n",
            )
            doc, errors = validator.validate_collection(root)
            self.assertEqual(len(doc["Settings"].requirements), 3)
            self.assertEqual(len(errors), 2, errors)
            self.assertTrue(all("keyword" in e.message for e in errors))

    def test_rejects_status_section(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "Settings", "\n## Status\n\nImplemented\n")
            documents, errors = validator.validate_collection(root)
            self.assertTrue(any("'Status' is not" in error.message for error in errors))

    def test_rejects_verification_section(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(
                root,
                "Settings",
                "\n## Verification\n\n- Confirm settings persist.\n",
            )
            documents, errors = validator.validate_collection(root)
            self.assertTrue(any("'Verification' is not" in error.message for error in errors))


if __name__ == "__main__":
    unittest.main()
