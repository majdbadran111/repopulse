import json
import os
import subprocess

import pytest

from repopulse import cli, core


def _git(repo, *args, env=None):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, env=env)


@pytest.fixture()
def repo(tmp_path):
    _git(tmp_path, "init", "-q")
    plan = [
        ("Ada", "ada@x.io", "2026-03-02T09:00:00+00:00", "core.py"),   # Monday
        ("Ada", "ada@x.io", "2026-03-02T10:00:00+00:00", "core.py"),
        ("Ada", "ada@x.io", "2026-03-03T10:00:00+00:00", "core.py"),
        ("Linus", "l@x.io", "2026-03-07T23:00:00+00:00", "docs.md"),   # Saturday
    ]
    for i, (name, email, when, fname) in enumerate(plan):
        (tmp_path / fname).write_text(f"change {i}\n")
        env = {
            **os.environ,
            "GIT_AUTHOR_NAME": name, "GIT_AUTHOR_EMAIL": email, "GIT_AUTHOR_DATE": when,
            "GIT_COMMITTER_NAME": name, "GIT_COMMITTER_EMAIL": email, "GIT_COMMITTER_DATE": when,
        }
        _git(tmp_path, "add", ".", env=env)
        _git(tmp_path, "commit", "-q", "-m", f"c{i}", env=env)
    return tmp_path


def test_summary(repo):
    s = core.summary(core.load_commits(str(repo)))
    assert s["commits"] == 4 and s["authors"] == 2
    assert s["first_commit"] == "2026-03-02" and s["active_days"] == 3
    assert s["top_authors"][0] == {"author": "Ada", "commits": 3}


def test_hotspots(repo):
    top = core.hotspots(core.load_commits(str(repo)), top=1)
    assert top[0]["file"] == "core.py" and top[0]["commits"] == 3


def test_bus_factor(repo):
    bf = core.bus_factor(core.load_commits(str(repo)))
    assert bf["bus_factor"] == 1 and bf["owners"][0]["author"] == "Ada"
    assert core.risk_label(1)[0] == "critical"


def test_heatmap(repo):
    grid = core.heatmap(core.load_commits(str(repo)))
    assert grid[0][9] == 1 and grid[0][10] == 1  # Monday 09h, 10h
    assert grid[5][23] == 1                       # Saturday 23h
    assert sum(map(sum, grid)) == 4


def test_cli_json(repo, capsys):
    assert cli.main(["summary", "-C", str(repo), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["commits"] == 4


def test_cli_text_outputs(repo, capsys):
    for cmd in ("summary", "hotspots", "busfactor", "heatmap"):
        assert cli.main([cmd, "-C", str(repo)]) == 0
    assert "Bus factor" in capsys.readouterr().out


def test_not_a_repo(tmp_path, capsys):
    assert cli.main(["summary", "-C", str(tmp_path)]) == 2
