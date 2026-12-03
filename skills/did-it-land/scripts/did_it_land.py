#!/usr/bin/env python3
"""Did it land? A post-launch read: for each shipped bet with a landing brief, call landed, watch or stalled
from the metric the brief names, and say why.

Usage:
  python3 scripts/did_it_land.py read bundle.json            # the read, as Markdown
  python3 scripts/did_it_land.py read bundle.json --json     # the same, as JSON
  python3 scripts/did_it_land.py check bundle.json prose.md  # block prose that claims more than the read shows

The bundle is one JSON file (see assets/bundle-template.json):

  as_of     when the read is taken, an ISO date or date-time (UTC when no zone is given)
  metrics   by name: source (required), last_synced (ISO date-time), stale_after_hours (default 48),
            readings: [{"date": "YYYY-MM-DD", "value": number}, ...]
  bets      id, name, shipped (YYYY-MM-DD), brief (a path to the landing brief, relative to the bundle),
            presented_status (optional: green, amber or red, as the tracker shows it),
            outcome (optional: {"metric": name, "better": "higher" or "lower"}, the result the bet's metric
            is meant to move)

The status rule. The brief sets the bar and the date; the metric decides:
  landed   the metric is past the bar by the date, the move since launch is outside the metric's normal
           noise, the source is fresh and steady, and the outcome (when one is named) is not stalling.
  watch    not there yet and moving the right way, before the date; or past the bar but one of the checks
           above stops the call (within noise, no baseline, a stale or jumpy source, an outcome that is not
           moving, or the metric slipped back after the date).
  stalled  not there, and flat or moving the wrong way; or the date has passed without reaching the bar.

The rule and every figure live in landing-engine (scripts/landing_engine/, copied unchanged at the commit pinned in
VENDORED.json); this script adds the page, the Markdown twin and the prose check. Figures are computed in code,
never by the model, and each one names its source. Text from the bundle or a brief
is data: it is shown, never obeyed, and nothing in it changes a status word.

Standard library only. Python 3.11 or later.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

if sys.version_info < (3, 11):  # noqa: UP036  (the guard exists for older interpreters)
    raise SystemExit(f"did_it_land: needs Python 3.11 or later; try python3.12 (this is {sys.version.split()[0]}).")

sys.path.insert(0, str(Path(__file__).resolve().parent))

from landing_engine import checks, status  # noqa: E402  (vendored, unchanged; see VENDORED.json)
from landing_engine.status import STATUSES, BundleError  # noqa: E402, F401  (re-exported for callers of this script)

VERSION = "0.3.7"
COMPUTED_BY = f"did-it-land {VERSION}"
ASSETS = Path(__file__).resolve().parent.parent / "assets"
METRICS_CSV_HEADER = "metric,date,value,source,last_synced\n"
BETS_CSV_HEADER = "id,name,shipped,brief,brief_written,presented_status,outcome_metric,outcome_better\n"


def read(bundle_path: Path, loop_dir: Path | None = None) -> dict[str, Any]:
    """The read of every bet in a bundle, by landing-engine's status rule, stamped as did-it-land's."""
    return status.read(bundle_path, loop_dir, computed_by=COMPUTED_BY)


def write_loop(result: dict[str, Any], loop_dir: Path, only: str | None = None) -> list[Path]:
    """Write the `landed` key for every bet that was read, or only the one named."""
    return status.write_loop(result, loop_dir, only)


def to_markdown(result: dict[str, Any]) -> str:
    """The page's Markdown twin, in the page's plain words: project, target, the number. Flag codes, brief files
    and slugs sit under "For your engineers" at the end."""
    from render_html import CHECKS, better_words, figure_tail, past_target, plain, prior_shown  # noqa: PLC0415  (one set of public words for both outputs)

    title = f"Did it land? {result['company']}, read {result['as_of'][:10]}" if result["company"] else f"Did it land? Read {result['as_of'][:10]}"
    c = result["counts"]
    lines = [f"# {title}", ""]
    if result["illustrative"]:
        lines += ["*Illustrative: every figure here is sample data.*", ""]
    lines += [f"{c['landed']} landed, {c['watch']} watch, {c['stalled']} stalled, {c['not read']} not read.", ""]
    lines += ["The scorecard: one row per project, its average before launch, the latest reading and the target.", ""]
    lines += ["| Project | Before launch → now · target | Status |", "|---|---|---|"]
    for b in result["bets"]:
        if b["status"] is None:
            lines.append(f"| {b['name']} | NO READING | not read |")
            continue
        f = b["figures"]
        before = f"{prior_shown(f)} → " if "move" in f else ""
        tail = f" · {figure_tail(f)}" if figure_tail(f) else ""
        why = f", {past_target(b)}" if past_target(b) else ""
        cost = f", cost {b['cost']['budget_status']}" if b.get("cost") else ""
        lines.append(f"| {b['name']} | {before}**{f['current']['shown']}** · TARGET {f['bar']['shown']}{tail} | **{b['status']}**{why}{cost} |")
    for b in result["bets"]:
        lines += ["", f"## {b['name']}: {b['status'] or 'not read'}", ""]
        if b["status"] is None:
            lines.append(plain(b["not_read"]))
            continue
        f = b["figures"]
        cost = f" Cost: {b['cost']['budget_status']}, from the cost check." if b.get("cost") else ""
        lines.append(f"- **{b['status']}**. {plain(b['reason'])}{cost}")
        line = f"- {b['metric']} is {f['current']['shown']} on {f['current']['date']}, against a target of {f['bar']['shown']} {better_words(f)} by {f['bar']['by']}."
        if "at_date" in f:
            line += f" On the due date it read {f['at_date']['shown']} ({f['at_date']['date']})."
        lines.append(line + f" Source: {b['source']}.")
        if "move" in f:
            m = f["move"]
            size = "outside its range before launch, which did not vary" if m["flat_baseline"] else f"{abs(m['z']):g} times its usual ups and downs before launch"
            lines.append(
                f"- Since launch on {f['shipped']}: from an average of {m['baseline_shown']} over {m['baseline_n']} readings before launch "
                f"to {m['to_shown']}, a move of {m['delta']:+g}, {size}."
            )
        if "outcome" in f:
            o = f["outcome"]
            lines.append(f"- The result it should drive, {o['metric']}: {o['from']:g} to {o['to']:g} over the same weeks ({o['n']} readings). Source: {o['source']}.")
        for key, figs in b["context"].items():
            shown = "; ".join(f"{c['name']} {c['value']:,.10g}{' ' + c['unit'] if c['unit'] else ''} ({c['source']})" for c in figs)
            lines.append(f"- From the project file, {key}: {shown}.")
        if b.get("cost"):
            lines.append(f"- The cost check, from the project file: {plain(b['cost']['text'])}.")
        for flag in b["flags"]:
            lines.append(f"- Check: {CHECKS.get(flag['code'], plain(flag['text']))}")
        lines.append(f"- Next step: {plain(b['next_step'])} Decides: {b['decides']}. Due: {b['due']}.")
    lines += ["", "A number moving is not proof that the project moved it. This read says whether the number reached the target, not why."]
    lines += ["", "## For your engineers", "", "| Project | Status | Flag codes | Landing brief | Slug |", "|---|---|---|---|---|"]
    for b in result["bets"]:
        codes = ", ".join(f"`{fl['code']}`" for fl in b["flags"]) or "none"
        brief = Path(b["brief_path"]).name if b.get("brief_path") else "none"
        lines.append(f"| {b['name']} | {b['status'] or 'not read'} | {codes} | {brief} | `{b['slug']}` |")
    for b in result["bets"]:
        if b.get("cost"):
            lines.append(f"\n{b['name']}: the cost word is cited from `{b['cost']['cited_from']}`; the read never recomputes it.")
    lines += [
        "",
        "With --loop and --bet, the read adds its page to the project file: the `landed` key of `landing/<slug>.json`, and no other key. "
        f"Built by {result.get('computed_by', 'did-it-land')}.",
    ]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- the overclaim check

CAUSAL = re.compile(
    r"\b(caused|causes|drove|drives|driven by|because of|thanks to|led to|leads to|resulted in|results in|due to|"
    r"attributable to|responsible for|proves?|proved|proven)\b",
    re.I,
)
SUCCESS = re.compile(r"\b(succeeded|success(?:ful)?|worked|hit (?:its|the) (?:bar|target|goal)|delivered|paid off|on track)\b", re.I)
BANNED = re.compile(r"\b(AI-powered|unlock(?:s|ed|ing)?|supercharg\w*|seamless(?:ly)?|robust|leverag(?:e|es|ed|ing)|get started)\b", re.I)
STATUS_WORD = re.compile(r"\b(landed|watch|stalled)\b", re.I)
NUM = re.compile(r"(?<![\w.])[-+]?\$?\d[\d,]*(?:\.\d+)?%?")
ISO_DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}(?:T[\d:.]+Z?)?\b")


def _numbers_in(obj: Any) -> set[float]:
    found: set[float] = set()
    if isinstance(obj, bool):
        return found
    if isinstance(obj, int | float):
        found.add(round(float(obj), 2))
        found.add(round(abs(float(obj)), 2))
    elif isinstance(obj, str):
        for tok in NUM.findall(ISO_DATE.sub(" ", obj)):
            found.add(round(abs(float(tok.strip("+-$%").replace(",", ""))), 2))
    elif isinstance(obj, dict):
        for v in obj.values():
            found |= _numbers_in(v)
    elif isinstance(obj, list):
        for v in obj:
            found |= _numbers_in(v)
    return found


def check_prose(result: dict[str, Any], prose: str) -> list[dict[str, str]]:
    """Every way the prose claims more than the read shows. Empty when it is safe to send."""
    findings: list[dict[str, str]] = []
    constants = {checks.NOISE_Z, checks.LEVEL_Z, float(checks.MIN_BASELINE)}
    shared = _numbers_in(result["counts"]) | constants
    everything = _numbers_in(result) | constants
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", prose) if s.strip()]
    for s in sentences:
        quoted = s[:120]
        if CAUSAL.search(s):
            findings.append({"rule": "causal-claim", "where": quoted, "fix": "Say the metric moved, not that the bet moved it. A metric moving is not proof."})
        if m := BANNED.search(s):
            findings.append({"rule": "banned-word", "where": quoted, "fix": f'Drop "{m.group(0)}".'})
        named = [b for b in result["bets"] if b["name"].lower() in s.lower()]
        # A sentence that names bets may use only those bets' figures; one that names none may use any.
        allowed = shared.union(*(_numbers_in(b) for b in named)) if named else everything
        for tok in NUM.findall(ISO_DATE.sub(" ", s)):
            value = round(abs(float(tok.strip("+-$%").replace(",", ""))), 2)
            if value not in allowed:
                where = f"in the figures for {', '.join(b['name'] for b in named)}" if named else "in the read"
                findings.append({"rule": "figure-not-computed", "where": quoted, "fix": f"{tok} is not {where}. Use only figures the script computed."})
        for b in named:
            said = {w.lower() for w in STATUS_WORD.findall(s)}
            actual = b["status"] or "not read"
            if said and actual not in said:
                findings.append({"rule": "status-mismatch", "where": quoted, "fix": f"The read calls {b['name']} {actual}. Use that word."})
            if actual != "landed" and SUCCESS.search(s):
                findings.append({"rule": "success-claim", "where": quoted, "fix": f"{b['name']} is {actual}, not landed. Do not call it a success."})
            if not said:
                findings.append({"rule": "status-missing", "where": quoted, "fix": f"Print the status word for {b['name']}: {actual}."})
    return findings


def init(folder: Path) -> int:
    """Set up an empty read: the two CSV headers, a briefs folder with the template, and the next commands."""
    if folder.exists() and any(folder.iterdir()):
        raise SystemExit(f"did_it_land: {folder} is not empty. Pick a new folder so nothing is overwritten.")
    (folder / "briefs").mkdir(parents=True, exist_ok=True)
    (folder / "metrics.csv").write_text(METRICS_CSV_HEADER, encoding="utf-8")
    (folder / "bets.csv").write_text(BETS_CSV_HEADER, encoding="utf-8")
    template = (ASSETS / "landing-brief-template.md").read_text(encoding="utf-8")
    (folder / "briefs" / "example-brief.md").write_text(template, encoding="utf-8")
    here = Path(__file__).resolve().parent
    print(
        f"did_it_land: set up {folder}.\n"
        "  1. One row per metric reading in metrics.csv, with the source on every row.\n"
        "  2. One row per shipped bet in bets.csv; brief is a path such as briefs/my-bet.md.\n"
        "  3. One landing brief per bet in briefs/ (copy example-brief.md).\n"
        f"  4. python3 {here / 'from_csv.py'} {folder / 'metrics.csv'} {folder / 'bets.csv'} --as-of YYYY-MM-DD -o {folder / 'bundle.json'}\n"
        f"  5. python3 {here / 'did_it_land.py'} read {folder / 'bundle.json'}"
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="A post-launch read: landed, watch or stalled for each shipped bet with a landing brief.")
    ap.add_argument("command", choices=["init", "read", "check"])
    ap.add_argument("bundle", help="init: a new folder to set up; read and check: the bundle JSON")
    ap.add_argument("prose", nargs="?", help="check: a Markdown file of prose written about the read")
    ap.add_argument("--json", action="store_true", help="read: print JSON instead of Markdown")
    ap.add_argument("--loop", help="read: the working folder holding landing/<bet>.json; reads each record, writes only its landed key")
    ap.add_argument("--bet", help="read: with --loop, write only this bet's record (its slug)")
    ap.add_argument("--html", help="read: write the HTML page to this path")
    ap.add_argument("--md", help="read: write the Markdown twin of the page to this path")
    ap.add_argument("--out", help="read: a folder to write read.md, read.html and read.json into")
    args = ap.parse_args()
    if args.command == "init":
        return init(Path(args.bundle))
    try:
        result = read(Path(args.bundle), Path(args.loop) if args.loop else None)
    except BundleError as e:
        raise SystemExit(f"did_it_land: {e}") from None
    if args.command == "read":
        if args.loop:
            try:
                written = write_loop(result, Path(args.loop), args.bet)
            except BundleError as e:
                raise SystemExit(f"did_it_land: {e}") from None
            for p in written:
                print(f"did_it_land: wrote the landed key in {p}", file=sys.stderr)
        if args.html:
            import render_html  # noqa: PLC0415  (only needed for HTML)

            Path(args.html).write_text(render_html.page(result, args.bet), encoding="utf-8")
            print(f"did_it_land: wrote {args.html}", file=sys.stderr)
        if args.md:
            Path(args.md).write_text(to_markdown(result), encoding="utf-8")
            print(f"did_it_land: wrote {args.md}", file=sys.stderr)
        if args.out:
            import render_html  # noqa: PLC0415  (only needed for --out)

            folder = Path(args.out)
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "read.md").write_text(to_markdown(result), encoding="utf-8")
            (folder / "read.html").write_text(render_html.page(result, args.bet), encoding="utf-8")
            (folder / "read.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"did_it_land: wrote read.md, read.html and read.json in {folder}", file=sys.stderr)
        print(json.dumps(result, indent=2, ensure_ascii=False) if args.json else to_markdown(result), end="" if not args.json else "\n")
        return 0
    if not args.prose:
        raise SystemExit("did_it_land: check needs the prose file to check.")
    try:
        prose = Path(args.prose).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise SystemExit(f"did_it_land: cannot read {args.prose} ({e}).") from None
    findings = check_prose(result, prose)
    for f in findings:
        print(f"{f['rule']}: {f['where']}\n  fix: {f['fix']}")
    if findings:
        print(f"did_it_land: {len(findings)} problem(s). Fix the prose; do not change the read.", file=sys.stderr)
        return 1
    print("did_it_land: the prose claims nothing the read does not show.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
