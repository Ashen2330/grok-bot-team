#!/usr/bin/env python3
"""Failure cases for scripts/check_docs.py, plus a pass on this repository.

Stdlib only. Each violation class (missing heading, bad hand-off, broken
link or count, arithmetic mismatch) is built in a temporary fixture so the
real docs stay untouched.
"""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]


def _load_checker():
    path = REPO / "scripts" / "check_docs.py"
    spec = importlib.util.spec_from_file_location("check_docs", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"could not load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check_docs = _load_checker()


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _bot(name: str, targets: list[str], drop_heading: str | None = None) -> str:
    chunks = [
        f"# {name} — role\n\n",
        "## Job\n\nDo the job. See [results](../trading-lab/results.md).\n\n",
        "## Rules\n\n- Be careful.\n\n",
        "## Routines\n\n- Daily.\n\n",
        "## Hand-offs\n\n| To | When |\n|---|---|\n",
    ]
    if drop_heading:
        chunks = [chunk for chunk in chunks if not chunk.startswith(f"## {drop_heading}\n")]
    lines = list(chunks)
    for target in targets:
        lines.append(f"| {target} | when needed |\n")
    return "".join(lines)


def _results(stated: str = "+1.00", wins_losses: str = "1 / 1", tag_r: str = "+1.00") -> str:
    return f"""# Results

## Headline

| | |
|---|---|
| Closed paper trades | **2** |
| Wins / losses | **{wins_losses}** |
| Sum of official R | **{stated}R** |

## Closed trades

| Closed | Market | Ticker | Theory tag | R |
|---:|---|---|---|---:|
| 1 | TW | AAA | demo / TW | +1.50 |
| 2 | TW | BBB | demo / TW | −0.50 |
| | | | **Total** | **+1.00** |

| Tag | Closed | Wins | Total R |
|---|---:|---:|---:|
| demo / TW | 2 | 1 | {tag_r} |
| Every other tag | 0 | — | — |
"""


def _readme(count_word: str = "Two", bare_word: str = "two", bea_link: str = "bots/bea.md") -> str:
    return f"""# Team

{count_word} specialized bots, plus the owner.

A standing team of {bare_word} bots.

Work is routed when more than five bots are involved.

| Bot | Job |
|---|---|
| [Ada](bots/ada.md) | Lead. See [results](trading-lab/results.md) and [site](https://example.com). |
| [Bea]({bea_link}) | Helper. Templates live in [bots/](bots/). |
"""


def _build(root: Path, **overrides: str) -> None:
    bea_link = overrides.get("bea_link", "bots/bea.md")
    count_word = overrides.get("count_word", "Two")
    bare_word = overrides.get("bare_word", "two")
    drop = overrides.get("drop_heading")
    handoff = overrides.get("handoff", "Bea / Ada / Owner")
    _write(root / "README.md", _readme(count_word, bare_word, bea_link))
    _write(root / "bots" / "ada.md", _bot("Ada", ["Bea", "Owner", handoff]))
    _write(
        root / "bots" / "bea.md",
        _bot("Bea", ["Ada", "Owner"], drop_heading=drop),
    )
    _write(
        root / "trading-lab" / "results.md",
        _results(
            stated=overrides.get("stated", "+1.00"),
            wins_losses=overrides.get("wins_losses", "1 / 1"),
            tag_r=overrides.get("tag_r", "+1.00"),
        ),
    )


class CheckDocsTests(unittest.TestCase):
    def test_real_repo_passes(self) -> None:
        errors = check_docs.check_repo(REPO)
        self.assertEqual(errors, [], "\n".join(errors))

    def test_valid_fixture_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _build(root)
            errors = check_docs.check_repo(root)
            self.assertEqual(errors, [], "\n".join(errors))

    def test_missing_heading_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _build(root, drop_heading="Routines")
            errors = check_docs.check_repo(root)
            self.assertTrue(errors)
            self.assertTrue(any("missing heading ## Routines" in error for error in errors))

    def test_bad_handoff_target_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _build(root, handoff="Nobody")
            errors = check_docs.check_repo(root)
            self.assertTrue(errors)
            self.assertTrue(any("hand-off target 'Nobody'" in error for error in errors))

    def test_broken_link_or_count_fails(self) -> None:
        cases = {
            "broken link": {"bea_link": "bots/missing.md"},
            "count": {"count_word": "Nine"},
            "relative link": {},
        }
        for name, overrides in cases.items():
            with self.subTest(name):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    _build(root, **overrides)
                    if name == "relative link":
                        ada = root / "bots" / "ada.md"
                        ada.write_text(
                            ada.read_text(encoding="utf-8") + "\nSee [gone](../no-such.md).\n",
                            encoding="utf-8",
                        )
                    errors = check_docs.check_repo(root)
                    self.assertTrue(errors, name)
                    blob = "\n".join(errors).lower()
                    if name == "count":
                        self.assertIn("says 9", blob)
                    else:
                        self.assertIn("does not", blob)

    def test_arithmetic_mismatch_fails(self) -> None:
        cases = {
            "stated total": {"stated": "+0.99"},
            "per-tag total": {"tag_r": "+1.50"},
            "wins plus losses": {"wins_losses": "2 / 1"},
        }
        for name, overrides in cases.items():
            with self.subTest(name):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    _build(root, **overrides)
                    errors = check_docs.check_repo(root)
                    self.assertTrue(errors, name)
                    blob = "\n".join(errors).lower()
                    self.assertTrue(
                        "sum" in blob or "wins" in blob or "closed count" in blob,
                        blob,
                    )


if __name__ == "__main__":
    unittest.main()
