# Contributing to DoneOrNot

Thanks for helping make "done" mean something. ⭐

## Ground rules

- **Zero dependencies.** DoneOrNot runs on Python 3.10+ standard library
  only. PRs that add a dependency need a very good reason.
- **Evidence, not promises.** Every receipt claim must be verifiable from
  the repo or the test run. If we can't prove it, we don't print it.
- **No network calls, no telemetry.** Ever. The receipt is a local file.

## Development

```bash
git clone https://github.com/apples090/done-or-not
cd done-or-not
python -m unittest discover -s tests -v   # run the tests
python doneornot.py --title "dev" --test-cmd "python -m unittest discover -s tests"
```

## Pull requests

1. Open an issue first for anything bigger than a bug fix.
2. Add or update tests for behavior changes — CI runs Python 3.10–3.13.
3. Keep the CLI backward compatible; new flags over changed meanings.
4. Dogfood it: attach the `receipt.md` from your own change to the PR.
   Yes, really. That's the whole point of this tool.

## Reporting bugs

Use the bug report template. Include your Python version, OS, the exact
command, and the generated `receipt.md` if you have one (scrub anything
private first).

## Ideas

Use the feature request template. Especially welcome: what else should a
receipt capture to catch an agent bluffing?
