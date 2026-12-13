#!/usr/bin/env python3
"""Check repository docs that can be verified without judgment.

Stdlib only. Exits 0 when every check passes, 1 otherwise.

Checks:
  - Every bots/*.md has the headings ## Job, ## Rules, ## Routines, ## Hand-offs.
  - README's bot table links to real files, every bots/*.md is linked from
    that table, and each team-size number word matches the file count.
  - Every hand-off target is a bot name, Owner, or a slash-separated list
    of those (the templates use pairs and three-way hand-offs).
  - Every relative Markdown link resolves to a file or directory in the repo.
  - trading-lab/results.md arithmetic: wins + losses = closed count, the R
    column sums to the stated total, and per-tag rows sum to that total.
"""

from __future__ import annotations

import re
import sys
import urllib.parse
from decimal import Decimal
from pathlib import Path


REQUIRED_HEADINGS = ("## Job", "## Rules", "## Routines", "## Hand-offs")

_UNITS = {
    "zero": 0,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
}
_TEENS = {
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
    "thirteen": 13,
    "fourteen": 14,
    "fifteen": 15,
    "sixteen": 16,
    "seventeen": 17,
    "eighteen": 18,
    "nineteen": 19,
}
_TENS = {
    "twenty": 20,
    "thirty": 30,
    "forty": 40,
    "fifty": 50,
    "sixty": 60,
    "seventy": 70,
    "eighty": 80,
    "ninety": 90,
}

_NUMBER_WORD = r"[A-Za-z]+(?:-[A-Za-z]+)?"
# "Twelve specialized bots" / "twelve specialized bots".
_SPECIALIZED_BOTS = re.compile(
    rf"\b({_NUMBER_WORD})\s+specialized\s+bots\b",
    re.IGNORECASE,
)
# A bare "twelve bots" claim. "team of twelve bots" counts; "more than two
# bots" does not, because that sentence is not stating the team size.
_BARE_BOTS = re.compile(
    rf"(?:^|(?<=[.!?]\s)|(?<=team of ))({_NUMBER_WORD})\s+bots\b",
    re.IGNORECASE | re.MULTILINE,
)

_LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
_FENCE = re.compile(r"^[ \t]*```[^\n]*\n.*?^[ \t]*```[ \t]*$", re.MULTILINE | re.DOTALL)
_SEPARATOR_CELL = re.compile(r"^:?-+:?$")
_SCHEME = re.compile(r"^[a-z][a-z0-9+.-]*:", re.IGNORECASE)


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    root = Path(args[0]).resolve() if args else Path(__file__).resolve().parents[1]
    errors = check_repo(root)
    if errors:
        for error in errors:
            print(error)
        print(f"{len(errors)} check(s) failed")
        return 1
    print("docs checks passed")
    return 0


def check_repo(root: Path) -> list[str]:
    root = root.resolve()
    errors: list[str] = []
    bot_files = sorted((root / "bots").glob("*.md")) if (root / "bots").is_dir() else []
    if not bot_files:
        errors.append("bots/: no bot templates found")
    names = _bot_names(root, bot_files, errors)
    errors.extend(_check_headings(root, bot_files))
    errors.extend(_check_readme_team(root, bot_files))
    errors.extend(_check_handoffs(root, bot_files, names))
    errors.extend(_check_relative_links(root))
    errors.extend(_check_results(root))
    return errors


def _bot_names(root: Path, bot_files: list[Path], errors: list[str]) -> dict[str, str]:
    """Map casefolded display names to themselves. Includes Owner."""
    names: dict[str, str] = {"owner": "Owner"}
    for path in bot_files:
        title = _read(path).splitlines()[0] if path.stat().st_size else ""
        match = re.match(r"^#\s+(.+?)\s+(?:—|–|-)\s+", title)
        if not match:
            errors.append(f"{_rel(root, path)}: first line is not a '# Name — role' title")
            continue
        name = match.group(1).strip()
        key = name.casefold()
        if key in names and key != "owner":
            errors.append(f"{_rel(root, path)}: duplicate bot name {name!r}")
            continue
        names[key] = name
    return names


def _check_headings(root: Path, bot_files: list[Path]) -> list[str]:
    errors: list[str] = []
    for path in bot_files:
        lines = {line.strip() for line in _strip_fences(_read(path)).splitlines()}
        for heading in REQUIRED_HEADINGS:
            if heading not in lines:
                errors.append(f"{_rel(root, path)}: missing heading {heading}")
    return errors


def _check_readme_team(root: Path, bot_files: list[Path]) -> list[str]:
    errors: list[str] = []
    readme_path = root / "README.md"
    if not readme_path.is_file():
        return ["README.md: file is missing"]
    text = _strip_fences(_read(readme_path))
    file_count = len(bot_files)
    claims = _team_size_claims(text)
    if not claims:
        errors.append("README.md: no team-size claim such as 'Twelve specialized bots'")
    for phrase, value in claims:
        if value != file_count:
            errors.append(
                f"README.md: {phrase!r} says {value} but bots/ has {file_count} file(s)"
            )

    table = _bot_table_rows(text)
    if table is None:
        errors.append("README.md: bot table (| Bot | Job |) is missing")
        return errors

    linked: set[Path] = set()
    for cells in table:
        for dest in _link_destinations(" ".join(cells)):
            kind, target = _classify_destination(dest)
            if kind != "path":
                continue
            resolved = _resolve_link(root, readme_path, target)
            if resolved is None or not _inside(root, resolved) or not resolved.exists():
                errors.append(f"README.md: bot table link {target!r} does not exist")
                continue
            if resolved.suffix == ".md" and resolved.parent == (root / "bots").resolve():
                linked.add(resolved)
    for path in bot_files:
        if path.resolve() not in linked:
            errors.append(f"README.md: {_rel(root, path)} is not linked from the bot table")
    return errors


def _team_size_claims(text: str) -> list[tuple[str, int]]:
    claims: list[tuple[str, int]] = []
    for pattern in (_SPECIALIZED_BOTS, _BARE_BOTS):
        for match in pattern.finditer(text):
            word = match.group(1)
            value = _number_word_value(word)
            if value is None:
                continue
            claims.append((match.group(0), value))
    return claims


def _number_word_value(word: str) -> int | None:
    key = word.lower()
    if key in _UNITS:
        return _UNITS[key]
    if key in _TEENS:
        return _TEENS[key]
    if key in _TENS:
        return _TENS[key]
    if "-" not in key:
        return None
    tens, rest = key.split("-", 1)
    if tens in _TENS and rest in _UNITS and _UNITS[rest] != 0:
        return _TENS[tens] + _UNITS[rest]
    return None


def _bot_table_rows(text: str) -> list[list[str]] | None:
    lines = text.splitlines()
    for index, line in enumerate(lines):
        cells = _split_row(line) if line.strip().startswith("|") else []
        plain = [_plain(cell).lower() for cell in cells]
        if plain[:2] != ["bot", "job"]:
            continue
        rows: list[list[str]] = []
        for follow in lines[index + 1 :]:
            if not follow.strip().startswith("|"):
                break
            parsed = _split_row(follow)
            if _is_separator(parsed):
                continue
            rows.append(parsed)
        return rows
    return None


def _check_handoffs(root: Path, bot_files: list[Path], names: dict[str, str]) -> list[str]:
    errors: list[str] = []
    for path in bot_files:
        section = _section(_strip_fences(_read(path)), "## Hand-offs")
        if section is None:
            continue
        rows = _first_table(section)
        if not rows:
            errors.append(f"{_rel(root, path)}: Hand-offs section has no table")
            continue
        body = rows[1:] if rows and _plain(rows[0][0]).lower() == "to" else rows
        if not body:
            errors.append(f"{_rel(root, path)}: Hand-offs section has no targets")
            continue
        for cells in body:
            target = _plain(cells[0]) if cells else ""
            if not target:
                errors.append(f"{_rel(root, path)}: empty hand-off target")
                continue
            for part in _handoff_parts(target):
                if part.casefold() not in names:
                    errors.append(
                        f"{_rel(root, path)}: hand-off target {part!r} "
                        "is not a bot, Owner, or a slash-separated list of those"
                    )
    return errors


def _handoff_parts(target: str) -> list[str]:
    return [part.strip() for part in target.split("/") if part.strip()]


def _check_relative_links(root: Path) -> list[str]:
    errors: list[str] = []
    for path in _markdown_files(root):
        text = _strip_fences(_read(path))
        for dest in _link_destinations(text):
            kind, target = _classify_destination(dest)
            if kind != "path":
                continue
            resolved = _resolve_link(root, path, target)
            if resolved is None or not _inside(root, resolved) or not resolved.exists():
                errors.append(
                    f"{_rel(root, path)}: relative link {target!r} does not resolve"
                )
    return errors


def _check_results(root: Path) -> list[str]:
    path = root / "trading-lab" / "results.md"
    rel = "trading-lab/results.md"
    if not path.is_file():
        return [f"{rel}: file is missing"]
    text = _read(path)
    errors: list[str] = []

    closed_cell = _labeled_cell(text, "Closed paper trades")
    wins_cell = _labeled_cell(text, "Wins / losses")
    total_cell = _labeled_cell(text, "Sum of official R")
    closed = _first_int(closed_cell) if closed_cell is not None else None
    wins_losses = _wins_losses(wins_cell) if wins_cell is not None else None
    stated = _first_decimal(total_cell) if total_cell is not None else None
    if closed is None or wins_losses is None or stated is None:
        errors.append(f"{rel}: headline is missing closed count, wins/losses, or sum of R")
        return errors
    wins, losses = wins_losses
    if wins + losses != closed:
        errors.append(f"{rel}: wins ({wins}) + losses ({losses}) != closed count ({closed})")

    trade_table = _table_with_headers(text, exact={"r"}, contains=())
    if trade_table is None:
        errors.append(f"{rel}: closed-trade table is missing")
        return errors
    header, data = trade_table
    r_index = _header_index(header, "r")
    trade_rs: list[Decimal] = []
    table_total: Decimal | None = None
    for cells in data:
        plain_cells = [_plain(cell).lower() for cell in cells]
        if "total" in plain_cells:
            table_total = _decimal_at(cells, r_index)
            if table_total is None:
                errors.append(f"{rel}: total row has no R value")
            continue
        value = _decimal_at(cells, r_index)
        if value is None:
            errors.append(f"{rel}: closed-trade row has no R value")
            continue
        trade_rs.append(value)
    if len(trade_rs) != closed:
        errors.append(f"{rel}: closed-trade rows ({len(trade_rs)}) != closed count ({closed})")
    win_rows = sum(1 for value in trade_rs if value > 0)
    loss_rows = sum(1 for value in trade_rs if value < 0)
    if win_rows != wins or loss_rows != losses:
        errors.append(
            f"{rel}: trade rows have {win_rows} win(s) and {loss_rows} loss(es), "
            f"headline says {wins} / {losses}"
        )
    column_sum = sum(trade_rs, Decimal("0"))
    if column_sum != stated:
        errors.append(f"{rel}: R column sums to {_fmt_r(column_sum)} but stated total is {_fmt_r(stated)}")
    if table_total is not None and table_total != stated:
        errors.append(
            f"{rel}: table total {_fmt_r(table_total)} != stated total {_fmt_r(stated)}"
        )

    tag_table = _table_with_headers(text, exact=set(), contains=("tag", "total r"))
    if tag_table is None:
        errors.append(f"{rel}: per-tag table is missing")
        return errors
    tag_header, tag_rows = tag_table
    closed_i = _header_index(tag_header, "closed")
    wins_i = _header_index(tag_header, "wins")
    total_i = _header_index(tag_header, "total r")
    tag_closed = 0
    tag_wins = 0
    tag_r = Decimal("0")
    for cells in tag_rows:
        count = _int_at(cells, closed_i)
        if count is None:
            errors.append(f"{rel}: per-tag row has no closed count")
            continue
        tag_closed += count
        win_value = _int_at(cells, wins_i)
        r_value = _decimal_at(cells, total_i)
        if count > 0 and (win_value is None or r_value is None):
            errors.append(f"{rel}: per-tag row with closed trades is missing wins or total R")
            continue
        if win_value is not None:
            tag_wins += win_value
        if r_value is not None:
            tag_r += r_value
    if tag_closed != closed:
        errors.append(f"{rel}: per-tag closed counts sum to {tag_closed}, not {closed}")
    if tag_wins != wins:
        errors.append(f"{rel}: per-tag wins sum to {tag_wins}, not {wins}")
    if tag_r != stated:
        errors.append(f"{rel}: per-tag Total R sums to {_fmt_r(tag_r)} but stated total is {_fmt_r(stated)}")
    return errors


def _markdown_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*.md"):
        rel_parts = path.relative_to(root).parts
        if any(part.startswith(".") for part in rel_parts):
            continue
        files.append(path)
    return sorted(files)


def _link_destinations(text: str) -> list[str]:
    return [match.group(1).strip() for match in _LINK.finditer(text)]


def _classify_destination(raw: str) -> tuple[str, str]:
    """Return ('external'|'anchor'|'path', target)."""
    dest = raw.strip()
    if dest.startswith("<"):
        end = dest.find(">")
        dest = dest[1:end] if end != -1 else dest[1:]
        dest = dest.strip()
    else:
        match = re.match(r"^(\S+?)(?:\s+(['\"]).*?\2)?\s*$", dest)
        if match:
            dest = match.group(1)
    if not dest or dest.startswith("#"):
        return ("anchor", dest)
    if dest.startswith("//") or (_SCHEME.match(dest) and not re.match(r"^[A-Za-z]:[\\/]", dest)):
        return ("external", dest)
    path, _, _fragment = dest.partition("#")
    path = urllib.parse.unquote(path.split("?", 1)[0]).strip()
    if not path:
        return ("anchor", dest)
    return ("path", path)


def _resolve_link(root: Path, source: Path, target: str) -> Path | None:
    if target.startswith("/"):
        return None
    try:
        return (source.parent / target).resolve()
    except OSError:
        return None


def _inside(root: Path, path: Path) -> bool:
    try:
        path.relative_to(root.resolve())
    except ValueError:
        return False
    return True


def _section(text: str, heading: str) -> str | None:
    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        if line.strip() == heading:
            start = index + 1
            break
    if start is None:
        return None
    end = len(lines)
    for index in range(start, len(lines)):
        if lines[index].startswith("## "):
            end = index
            break
    return "\n".join(lines[start:end])


def _first_table(text: str) -> list[list[str]]:
    rows: list[list[str]] = []
    started = False
    for line in text.splitlines():
        if line.strip().startswith("|"):
            started = True
            parsed = _split_row(line)
            if _is_separator(parsed):
                continue
            rows.append(parsed)
        elif started:
            break
    return rows


def _table_with_headers(
    text: str,
    exact: set[str],
    contains: tuple[str, ...],
) -> tuple[list[str], list[list[str]]] | None:
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        if not lines[index].strip().startswith("|"):
            index += 1
            continue
        block: list[str] = []
        while index < len(lines) and lines[index].strip().startswith("|"):
            block.append(lines[index])
            index += 1
        rows = [_split_row(line) for line in block]
        rows = [row for row in rows if not _is_separator(row)]
        if not rows:
            continue
        header = [_plain(cell).lower() for cell in rows[0]]
        if exact and exact <= set(header) and all(name in header for name in contains):
            return rows[0], rows[1:]
        if not exact and contains and all(name in header for name in contains):
            return rows[0], rows[1:]
    return None


def _header_index(header: list[str], name: str) -> int:
    plain = [_plain(cell).lower() for cell in header]
    return plain.index(name)


def _labeled_cell(text: str, label: str) -> str | None:
    wanted = label.lower()
    for line in text.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = _split_row(line)
        if cells and _plain(cells[0]).lower() == wanted:
            return cells[1] if len(cells) > 1 else ""
    return None


def _split_row(line: str) -> list[str]:
    raw = line.strip()
    if raw.startswith("|"):
        raw = raw[1:]
    if raw.endswith("|"):
        raw = raw[:-1]
    return [cell.strip() for cell in raw.split("|")]


def _is_separator(cells: list[str]) -> bool:
    return bool(cells) and all(_SEPARATOR_CELL.match(cell.replace(" ", "")) for cell in cells)


def _plain(cell: str) -> str:
    return cell.replace("*", "").replace("`", "").strip()


def _first_int(cell: str) -> int | None:
    match = re.search(r"\d+", _plain(cell))
    return int(match.group(0)) if match else None


def _wins_losses(cell: str) -> tuple[int, int] | None:
    match = re.search(r"(\d+)\s*/\s*(\d+)", _plain(cell))
    if not match:
        return None
    return int(match.group(1)), int(match.group(2))


def _normalize_number(cell: str) -> str:
    return _plain(cell).replace("−", "-").replace("–", "-")


def _first_decimal(cell: str) -> Decimal | None:
    match = re.search(r"[+-]?\d+(?:\.\d+)?", _normalize_number(cell))
    if not match:
        return None
    return Decimal(match.group(0))


def _decimal_at(cells: list[str], index: int) -> Decimal | None:
    if index >= len(cells):
        return None
    return _first_decimal(cells[index])


def _int_at(cells: list[str], index: int) -> int | None:
    if index >= len(cells):
        return None
    plain = _normalize_number(cells[index])
    if not re.fullmatch(r"[+-]?\d+", plain):
        return None
    return int(plain)


def _fmt_r(value: Decimal) -> str:
    text = format(value, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    if value > 0:
        return f"+{text}"
    return text


def _strip_fences(text: str) -> str:
    return _FENCE.sub("", text)


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _rel(root: Path, path: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


if __name__ == "__main__":
    sys.exit(main())
