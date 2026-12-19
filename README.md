# 🫀 repopulse

**Take the pulse of any git repo in one command.**
Activity, hotspots, bus factor and a commit heatmap. Zero dependencies, pure Python stdlib.

[![CI](https://github.com/majdbadran111/repopulse/actions/workflows/ci.yml/badge.svg)](https://github.com/majdbadran111/repopulse/actions)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen)

## Why

Before you join, audit or take over a codebase you want quick answers:
*Who actually writes this? Which files are always on fire? What happens if one person leaves? When does the team really work?*
`repopulse` answers those from `git log` alone, with no server, no account and no config.

## Install

```bash
pip install git+https://github.com/majdbadran111/repopulse
```

or from a clone:

```bash
git clone https://github.com/majdbadran111/repopulse && cd repopulse
pip install -e .
```

## Usage

```bash
repopulse summary                      # commits, authors, activity range
repopulse hotspots --top 10            # most frequently changed files
repopulse busfactor                    # how concentrated is the knowledge?
repopulse heatmap                      # weekday x hour commit heatmap

repopulse summary -C ../other-repo --since "6 months ago" --json
```

Every command supports `-C PATH`, `--since`, `--branch` and `--json`.

## Example

```text
$ repopulse summary
60 commits · 3 authors
2026-06-01 → 2026-08-05 (65 days, 47 active)

Top authors
  Maya   28
  Jonas  21
  Sam    11

$ repopulse hotspots --top 5
file               commits  lines
src/api.py              26    161
src/db.py               21    190
src/utils.py             5     28
tests/test_api.py        4     14
README.md                3     32

$ repopulse busfactor
Bus factor: 2  [risky] knowledge is concentrated in two people

  Maya  47%
  Jonas  35%

$ repopulse heatmap
     0        3        6        9        12       15       18       21
Mon                             ░░ ██ ░░             ▒▒                ██
Tue                             ▒▒             ░░ ░░                      ░░
Wed                             ▓▓ ░░ ░░       ░░    ▒▒                   ░░
Thu                             ░░ ▓▓ ░░       ▒▒ ▒▒ ▒▒                   ░░
Fri                                ▒▒             ░░                      ▓▓
Sat                             ▒▒    ▒▒       ▓▓                      ░░ ░░
Sun                                ░░ ░░          ░░ ▓▓                ░░
```

## How it works

- **Hotspots**: files ranked by number of commits touching them, then by lines changed. High and frequent usually means refactor candidate.
- **Bus factor**: the smallest set of authors who wrote at least 50% of all commits. 1 is critical, 2 is risky, 3 or more is healthy.
- **Heatmap**: commit counts by weekday and hour in each author's local time.
- Merge commits are ignored so history isn't double counted.

## Development

```bash
pip install -e ".[dev]"
pytest
```

See [CONTRIBUTING.md](CONTRIBUTING.md). Good first issues: CSV output, `--author` filter, colour, ignore patterns for lockfiles.

## Roadmap

- [ ] `--format csv|markdown`
- [ ] per-directory bus factor
- [ ] `repopulse compare main..feature`
- [ ] PyPI release

## License

MIT
