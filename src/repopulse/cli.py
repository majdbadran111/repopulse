from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from . import __version__, core

_SHADES = " ░▒▓█"
_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def _render_summary(d: dict) -> str:
    lines = [
        f"{d['commits']} commits · {d['authors']} authors",
        f"{d['first_commit']} → {d['last_commit']} "
        f"({d['span_days']} days, {d['active_days']} active)",
        "",
        "Top authors",
    ]
    width = max(len(a["author"]) for a in d["top_authors"])
    for a in d["top_authors"]:
        lines.append(f"  {a['author']:<{width}}  {a['commits']}")
    return "\n".join(lines)


def _render_hotspots(rows: List[dict]) -> str:
    width = max(len(r["file"]) for r in rows) if rows else 4
    out = [f"{'file':<{width}}  commits  lines"]
    out += [f"{r['file']:<{width}}  {r['commits']:>7}  {r['lines_changed']:>5}" for r in rows]
    return "\n".join(out)


def _render_bus(d: dict) -> str:
    label, why = core.risk_label(d["bus_factor"])
    out = [f"Bus factor: {d['bus_factor']}  [{label}] {why}", ""]
    out += [f"  {o['author']}  {o['share']:.0%}" for o in d["owners"]]
    return "\n".join(out)


def _render_heatmap(grid: List[List[int]]) -> str:
    peak = max(max(row) for row in grid) or 1
    header = "     " + "".join(f"{h:<3}" if h % 3 == 0 else "   " for h in range(24))
    out = [header.rstrip()]
    for day, row in zip(_DAYS, grid):
        cells = "".join(
            _SHADES[min(len(_SHADES) - 1, -(-v * (len(_SHADES) - 1) // peak))] * 2 + " "
            for v in row
        )
        out.append(f"{day}  {cells}".rstrip())
    return "\n".join(out)


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("-C", "--path", default=".", help="repository path (default: .)")
    common.add_argument("--since", help='only commits after this date, e.g. "6 months ago"')
    common.add_argument("--branch", help="branch or ref to analyse (default: HEAD)")
    common.add_argument("--json", action="store_true", help="machine-readable output")

    p = argparse.ArgumentParser(prog="repopulse", description=__doc__)
    p.add_argument("--version", action="version", version=f"repopulse {__version__}")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("summary", parents=[common], help="commits, authors, activity range")
    h = sub.add_parser("hotspots", parents=[common], help="most frequently changed files")
    h.add_argument("--top", type=int, default=10, help="how many files (default: 10)")
    sub.add_parser("busfactor", parents=[common], help="how concentrated is the knowledge?")
    sub.add_parser("heatmap", parents=[common], help="weekday x hour commit heatmap")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        commits = core.load_commits(args.path, args.since, args.branch)
    except core.GitError as exc:
        print(f"repopulse: {exc}", file=sys.stderr)
        return 2
    if not commits:
        print("repopulse: no commits found", file=sys.stderr)
        return 1

    if args.command == "summary":
        data, render = core.summary(commits), _render_summary
    elif args.command == "hotspots":
        data, render = core.hotspots(commits, args.top), _render_hotspots
    elif args.command == "busfactor":
        data, render = core.bus_factor(commits), _render_bus
    else:
        data, render = core.heatmap(commits), _render_heatmap

    print(json.dumps(data, indent=2) if args.json else render(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
