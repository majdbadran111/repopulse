# Contributing

Thanks for helping out! The project is intentionally tiny and dependency-free.

```bash
git clone https://github.com/majdbadran111/repopulse && cd repopulse
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

- Keep runtime dependencies at zero (stdlib only).
- Add a test for every new command or option.
- Open an issue first for bigger ideas (new metrics, output formats).

Good first issues: `--format csv`, `--author` filter, colour output, ignore-patterns for lockfiles.
