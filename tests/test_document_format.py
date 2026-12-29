"""End-to-end coverage for the Keystone document format."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VALIDATE = ROOT / "scripts" / "validate_feature_spec.py"
IMPACT = ROOT / "scripts" / "impact_feature_spec.py"
EXPLAIN = ROOT / "scripts" / "explain_feature_spec.py"


class DocumentFormatTests(unittest.TestCase):
    def collection(self, files: dict[str, str]) -> Path:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        for filename, body in files.items():
            (root / filename).write_text(body, encoding="utf-8")
        return root

    def run_tool(self, script: Path, root: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", str(script), str(root), *arguments],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_all_commands_agree_across_states_missing_parents_and_cycles(self) -> None:
        def feature(key, extra=""):
            name = key.removeprefix("TODO.")
            return f"# {name}\n## Requirements\n- {key} MUST work.\n" + extra

        def exception(source):
            return (
                "## Exceptions\n### Limited access\n"
                f"Source: `{source}`\nException: Readers MAY wait.\nRationale: Offline.\n"
            )

        child = "App.Team.Queue"
        documents = {
            "App": "## Related specifications\n- `Bridge`\n",
            "TODO.App": "",
            child: exception("App") + "## Related specifications\n- `App`. First.\n- [Again](App.md). Second.\n",
            "TODO." + child: exception("TODO.App") + "## Related specifications\n- `TODO.App`\n",
            "App.Z": "## Related specifications\n- `App`\n",
            "Bridge": "## Related specifications\n- `App`\n",
            "Apparel": "## Related specifications\n- `Bridge`\n",
        }
        root = self.collection({key + ".md": feature(key, extra) for key, extra in documents.items()})
        before = {path: path.read_bytes() for path in root.iterdir()}
        check = self.run_tool(VALIDATE, root, "--migration")
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertIn("5 active specifications and 2 TODO documents", check.stdout)
        self.assertIn("7 requirements, 2 exceptions, 7 related entries", check.stdout)

        current = self.run_tool(EXPLAIN, root, child)
        self.assertEqual(current.returncode, 0, current.stderr)
        self.assertNotIn("TODO.", current.stdout)
        self.assertNotIn("Bridge MUST", current.stdout)
        proposal = self.run_tool(EXPLAIN, root, child, "--todo")
        self.assertEqual(proposal.returncode, 0, proposal.stderr)
        rules = [line for line in proposal.stdout.splitlines() if "MUST work" in line]
        order = ["App", child, "TODO.App", "TODO." + child]
        self.assertEqual(rules, [f"- {key} MUST work. [{key}.md:3]" for key in order])
        for key in (child, "TODO." + child):
            self.assertIn(f"[{key}.md:5]", proposal.stdout)
            self.assertIn(f"Rationale: Offline. [{key}.md:8]", proposal.stdout)
        self.assertIn("TODO.App (TODO) [TODO.App.Team.Queue.md:10]", proposal.stdout)

        report = self.run_tool(IMPACT, root, "App")
        self.assertEqual(report.returncode, 0, report.stderr)
        self.assertIn("Future TODO context\n- TODO.App (TODO)", report.stdout)
        self.assertIn("TODO descendants\n- TODO.App.Team.Queue (TODO)", report.stdout)
        self.assertIn("Source: `App` [App.Team.Queue.md:6]", report.stdout)
        self.assertNotIn("Apparel", report.stdout)
        citations = [line for line in report.stdout.splitlines() if " -> " in line]
        self.assertEqual(citations, [
            "- App.Team.Queue (active) -> App [App.Team.Queue.md:10]. First.",
            "- App.Team.Queue (active) -> App [App.Team.Queue.md:11]. Second.",
            "- App.Z (active) -> App [App.Z.md:5]",
            "- Bridge (active) -> App [Bridge.md:5]",
        ])
        future = self.run_tool(IMPACT, root, "App", "--todo")
        self.assertEqual(future.returncode, 0, future.stderr)
        self.assertIn("Matching active definition\n- App (active)", future.stdout)
        self.assertIn("Source: `TODO.App` [TODO.App.Team.Queue.md:6]", future.stdout)
        self.assertIn("-> TODO.App [TODO.App.Team.Queue.md:10]", future.stdout)
        self.assertNotIn("Active descendants", future.stdout)
        self.assertNotIn("Bridge", future.stdout)
        self.assertEqual(before, {path: path.read_bytes() for path in root.iterdir()})

    def test_accepts_groups_wrapping_links_and_complete_exception(self) -> None:
        root = self.collection(
            {
                "Leash.md": """# Leash

## Requirements

- Leash MUST require a live connection to show a walk.
""",
                "Leash.Settings.md": "# Leash.Settings\n## Requirements\n- Settings MAY change.\n",
                "Leash.Walks.md": """# Leash.Walks

## Requirements

- A walk MUST identify its requested time.
""",
                "Leash.Users.md": """A short purpose paragraph may precede the first heading.

~~~~markdown
# Example
## Requirements
- This fenced rule MUST be ignored.
~~~~

# Leash.Users

## Requirements

### Access

- A user
  MUST see only the information needed for the user's role.

### Recovery

- A failed change MUST preserve the last confirmed state.

## Exceptions

### Offline access

Source: `Leash`

Exception: Previously downloaded walks MAY remain
readable offline.

Rationale: Users need access
to their own walks without a connection.

## Related specifications

- `Leash.Settings`. Check the connection policy.
- [Walks](./Leash.Walks.md#requests).
  Check the shared request lifecycle.
""",
            }
        )

        validation = self.run_tool(VALIDATE, root)
        self.assertEqual(validation.returncode, 0, validation.stderr)

        report = self.run_tool(EXPLAIN, root, "Leash.Users")
        self.assertEqual(report.returncode, 0, report.stderr)
        self.assertIn("### Access", report.stdout)
        self.assertIn("A user MUST see only the information needed for the user's role.", report.stdout)
        self.assertNotIn("fenced rule", report.stdout)
        self.assertIn("A failed change MUST preserve the last confirmed state.", report.stdout)
        self.assertIn("Leash.Settings (active). Check the connection policy.", report.stdout)
        self.assertIn("Leash.Walks (active). Check the shared request lifecycle.", report.stdout)
        self.assertNotIn("Settings MAY change.", report.stdout)
        self.assertNotIn("A walk MUST identify", report.stdout)
        self.assertIn("MAY remain readable offline.", report.stdout)
        self.assertIn("Offline access", report.stdout)
        self.assertIn("Source: `Leash`", report.stdout)
        self.assertIn("Rationale: Users need access to their own walks", report.stdout)

    def test_inheritance_and_todo_reports_keep_states_separate(self) -> None:
        root = self.collection(
            {
                "Leash.md": "# Leash\n\n## Requirements\n\n- Leash MUST protect users.\n",
                "Leash.Walks.md": "# Leash.Walks\n\n## Requirements\n\n- Walks MUST be visible.\n",
                "TODO.Leash.Walks.md": "# Leash.Walks\n\n## Requirements\n\n- Walks MUST support recurring times.\n",
            }
        )

        current = self.run_tool(EXPLAIN, root, "Leash.Walks")
        self.assertEqual(current.returncode, 0, current.stderr)
        self.assertIn("Walks MUST be visible.", current.stdout)
        self.assertNotIn("recurring times", current.stdout)

        proposed = self.run_tool(EXPLAIN, root, "Leash.Walks", "--todo")
        self.assertEqual(proposed.returncode, 0, proposed.stderr)
        self.assertIn("Effective active requirements", proposed.stdout)
        self.assertIn("Intended TODO requirements", proposed.stdout)
        self.assertIn("Walks MUST support recurring times.", proposed.stdout)

    def test_rejects_missing_and_duplicate_requirements_sections(self) -> None:
        for body in (
            "# Leash.Users\n\nA document without a requirements section.\n",
            "# Leash.Users\n## Requirements\n",
            "# Leash.Users\n## Requirements\n### Empty group\n",
            "## Notes\n# Leash.Users\n## Requirements\n- Users MUST sign in.\n",
            "# Leash.Users\n## Requirements\n- Users MUST sign in.\n  - Nested MUST fail.\n",
            "# Leash.Users\n## Requirements\n- Users MUST sign in.\nUnindented wrap.\n",
            """# Leash.Users

## Requirements

- A user MUST sign in.

## Requirements

- A user MUST sign out.
""",
        ):
            result = self.run_tool(VALIDATE, self.collection({"Leash.Users.md": body}))
            self.assertEqual(result.returncode, 1, result.stderr)

    def test_rejects_normative_bullets_outside_requirements_including_wrapped_keyword(self) -> None:
        body = """# Leash.Users

## Requirements

- A user MUST sign in.

## Notes

- This looks descriptive on the first line
  but MUST remain outside the contract.
"""
        root = self.collection({"Leash.Users.md": body})
        result = self.run_tool(VALIDATE, root)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("Leash.Users.md:9:", result.stderr)
        report = self.run_tool(EXPLAIN, root, "Leash.Users")
        self.assertEqual(report.returncode, 1)
        self.assertEqual(report.stderr, result.stderr)
        self.assertEqual(report.stdout, "")

    def test_fenced_examples_do_not_supply_requirements_or_references(self) -> None:
        root = self.collection(
            {
                "Leash.md": """# Leash

## Requirements

- Leash MUST protect users.

```markdown
## Requirements
- A fake rule MUST NOT appear in the report.
## Exceptions
### Fake exception
Source: `Missing.Parent`
## Related specifications
- `Missing.Feature`
```
""",
            }
        )
        validation = self.run_tool(VALIDATE, root)
        self.assertEqual(validation.returncode, 0, validation.stderr)
        report = self.run_tool(EXPLAIN, root, "Leash")
        self.assertEqual(report.returncode, 0, report.stderr)
        self.assertNotIn("fake rule", report.stdout.lower())
        self.assertNotIn("Missing.Feature", report.stdout)

    def test_rejects_requirement_keyword_only_in_markup(self) -> None:
        for requirement in (
            "- The value is `MUST`.",
            "- The value is [provided](MUST).",
            "- The value is <MUST>.",
            '- The value is <span title="MAY">optional</span>.',
            "- The value is ``SHOULD``.",
            "- Users MUSTARD or may choose.",
        ):
            body = f"# Leash.Users\n\n## Requirements\n\n{requirement}\n"
            result = self.run_tool(VALIDATE, self.collection({"Leash.Users.md": body}))
            self.assertEqual(result.returncode, 1, result.stderr)

    def test_rejects_incomplete_adjacent_exceptions(self) -> None:
        body = """# Leash.Users

## Requirements

- A user MUST sign in.

## Exceptions

### First

Source: `Leash`
Exception: Users MAY remain offline.

### Second

Rationale: This exception has no source or statement.
"""
        root = self.collection({
            "Leash.md": "# Leash\n## Requirements\n- Leash MUST protect users.\n",
            "Leash.Users.md": body,
        })
        result = self.run_tool(VALIDATE, root)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("First: provide a nonempty Rationale:", result.stderr)
        self.assertIn("Second: provide a nonempty Source:", result.stderr)
        self.assertIn("Second: provide a nonempty Exception:", result.stderr)

    def test_rejects_multiple_targets_in_one_related_entry_and_unknown_targets(self) -> None:
        for related in (
            "- `Leash.Walks`, `Leash.Settings`\n",
            "- [Walks](Leash.Missing.md)\n",
            "- [Walks](Leash.walks.md)\n",
            "- [   ](Leash.Walks.md)\n",
            "- [Walks](Leash.Walks.md) followed by [Settings](Leash.Settings.md)\n",
            "- [Walks](Leash.Walks.md?mode=full)\n",
            "- [Walks](../Leash.Walks.md)\n",
            "- [Walks](sub/Leash.Walks.md)\n",
            "- [Walks](https://example.test/Leash.Walks.md)\n",
            "- [Walks](TODO.Leash.Walks.md)\n",
            "- https://example.test/Leash.Walks.md\n",
        ):
            body = "# Leash.Users\n\n## Requirements\n\n- A user MUST sign in.\n\n## Related specifications\n\n" + related
            result = self.run_tool(
                VALIDATE,
                self.collection(
                    {
                        "Leash.Users.md": body,
                        "Leash.Settings.md": "# Leash.Settings\n## Requirements\n- Settings MAY change.\n",
                        "TODO.Leash.Walks.md": "# Leash.Walks\n## Requirements\n- Owners MAY cancel.\n",
                        "Leash.Walks.md": "# Leash.Walks\n\n## Requirements\n\n- Walks MUST be visible.\n",
                    }
                ),
            )
            self.assertEqual(result.returncode, 1, result.stderr)

    def test_todo_marker_requires_todo_mode_and_missing_paths_have_exit_two(self) -> None:
        root = self.collection(
            {
                "TODO.Leash.Users.md": "# Leash.Users\n\n## Requirements\n\n- Users MUST sign in.\n",
            }
        )
        wrong_state = self.run_tool(EXPLAIN, root, "TODO.Leash.Users")
        self.assertEqual(wrong_state.returncode, 2, wrong_state.stderr)
        self.assertNotIn("Users MUST sign in", wrong_state.stdout)

        missing = self.run_tool(EXPLAIN, root, "Leash.Users")
        self.assertEqual(missing.returncode, 2, missing.stderr)
        invalid_path = self.run_tool(VALIDATE, root / "missing")
        self.assertEqual(invalid_path.returncode, 2, invalid_path.stderr)


if __name__ == "__main__":
    unittest.main()
