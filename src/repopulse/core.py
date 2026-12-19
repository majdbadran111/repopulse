"""Git history loading and analysis. Pure stdlib, no third-party deps."""

from __future__ import annotations

import subprocess
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional, Tuple

_REC = "\x1e"  # record separator between commits
_SEP = "\x1f"  # unit separator between fields


class GitError(RuntimeError):
    """Raised when git cannot read the repository."""


@dataclass
class Commit:
    sha: str
    author: str
    email: str
    when: datetime
    files: Dict[str, int]  # path -> lines added + deleted


def load_commits(
    path: str = ".", since: Optional[str] = None, branch: Optional[str] = None
) -> List[Commit]:
    """Read non-merge commits (newest first) from the repo at ``path``."""
    fmt = _REC + _SEP.join(["%H", "%an", "%ae", "%aI"])
    cmd = ["git", "-C", path, "log", "--numstat", "--no-merges", f"--pretty=format:{fmt}"]
    if since:
        cmd.append(f"--since={since}")
    if branch:
        cmd.append(branch)
    try:
        res = subprocess.run(cmd, capture_output=True, text=True)
    except FileNotFoundError as exc:
        raise GitError("git is not installed or not on PATH") from exc
    if res.returncode != 0:
        raise GitError(res.stderr.strip() or "git log failed")

    commits: List[Commit] = []
    for chunk in res.stdout.split(_REC):
        chunk = chunk.strip("\n")
        if not chunk:
            continue
        head, _, body = chunk.partition("\n")
        sha, name, email, iso = head.split(_SEP)
        files: Dict[str, int] = {}
        for line in body.splitlines():
            parts = line.split("\t")
            if len(parts) != 3:
                continue
            added, deleted, fpath = parts
            churn = 0 if "-" in (added, deleted) else int(added) + int(deleted)
            files[fpath] = files.get(fpath, 0) + churn
        commits.append(Commit(sha, name, email, datetime.fromisoformat(iso), files))
    return commits


def summary(commits: List[Commit]) -> dict:
    dates = [c.when for c in commits]
    first, last = min(dates), max(dates)
    authors = Counter(c.author for c in commits)
    return {
        "commits": len(commits),
        "authors": len(authors),
        "first_commit": first.date().isoformat(),
        "last_commit": last.date().isoformat(),
        "span_days": (last.date() - first.date()).days,
        "active_days": len({d.date() for d in dates}),
        "top_authors": [{"author": a, "commits": n} for a, n in authors.most_common(5)],
    }


def hotspots(commits: List[Commit], top: int = 10) -> List[dict]:
    """Files that change most often. High churn + many commits = refactor candidates."""
    touched: Counter = Counter()
    churn: Counter = Counter()
    for c in commits:
        for fpath, lines in c.files.items():
            touched[fpath] += 1
            churn[fpath] += lines
    ranked = sorted(touched, key=lambda f: (touched[f], churn[f]), reverse=True)[:top]
    return [{"file": f, "commits": touched[f], "lines_changed": churn[f]} for f in ranked]


def bus_factor(commits: List[Commit], threshold: float = 0.5) -> dict:
    """Smallest number of authors who together wrote >= ``threshold`` of all commits."""
    counts = Counter(c.author for c in commits)
    total = sum(counts.values())
    covered, owners = 0, []
    for author, n in counts.most_common():
        owners.append({"author": author, "share": round(n / total, 3)})
        covered += n
        if covered / total >= threshold:
            break
    return {"bus_factor": len(owners), "threshold": threshold, "owners": owners}


def heatmap(commits: List[Commit]) -> List[List[int]]:
    """7x24 matrix of commit counts: rows Mon..Sun, columns hour of day (author-local)."""
    grid = [[0] * 24 for _ in range(7)]
    for c in commits:
        grid[c.when.weekday()][c.when.hour] += 1
    return grid


def risk_label(bf: int) -> Tuple[str, str]:
    if bf <= 1:
        return "critical", "one person holds most of the knowledge"
    if bf == 2:
        return "risky", "knowledge is concentrated in two people"
    return "healthy", "knowledge is spread across the team"
