# AGENTS.md

This repository is an OVOS option matcher plugin.
It maps a spoken answer to one of the options that `OVOSSkill.ask_selection` offered.

## Map

| Path | Content |
|------|---------|
| `ovos_option_matcher_fuzzy/__init__.py` | `FuzzyOptionMatcherPlugin` and the language lookup |
| `ovos_option_matcher_fuzzy/locale/<tag>/last.voc` | words for "last", which the package ships |
| `locale/<tag>/last.voc` | copy of the same files, which OVOS Localize reads and the code does not |
| `ovos_option_matcher_fuzzy/version.py` | version, which the release workflows write |
| `pyproject.toml` | dependencies and the `opm.agents.option_matcher` entry point |
| `test/` | unit tests |
| `docs/` | user pages and `check_examples.py` |

## Commands

`.github/workflows/build-tests.yml` runs the tests in `test/`:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e . pytest
.venv/bin/python -m pytest test
```

`.github/workflows/lint.yml` runs ruff:

```bash
ruff check .
```

Check the pages against the source and the tests. No workflow runs this check.

```bash
python3 docs/check_examples.py
```

## Rules that tests and workflows enforce

- The entry point `ovos-option-matcher-fuzzy-plugin` is discoverable (`test/`).
- A tag with no region reads its default region: `pt` is `pt-PT` (`test/test_fuzzy_option_matcher.py`).
- An unsupported language raises `ValueError` in the vocabulary lookup (same file).
- An article names no position, and a number out of range picks nothing (same file).

## Rules for changes

- Change a `last.voc` file in the two locale folders.
- Do not edit `version.py`.
- A new example line `matcher.match_option(...)  # result` needs a test that asserts that result.
