# DoneOrNot

**Your AI agent said "done." DoneOrNot checks the evidence.**

One command generates a `receipt.md`: git diff stats, test command results,
file hashes, branch/HEAD and timestamps — an evidence pack you can paste
into a PR or hand to a reviewer.

> It proves evidence exists. It does **not** prove the work is correct.
> No tool can promise that. This one just makes "trust me, it's done"
> impossible to say with a straight face.

**中文卖点：agent 说「做完了」不算，拿出证据才算。** 一条命令生成验收回执：
改了哪些文件、增删多少行、测试跑没跑、过没过、文件哈希是多少，全部落盘成
`receipt.md`，贴进 PR 就能验收。只证明证据存在，不宣称保证做对。

## Quick start

No dependencies. Python 3.10+ and git are all you need.

```bash
# in your project repo, after your agent finishes a task:
python3 doneornot.py --title "Fix login redirect" --test-cmd "pytest -q"
cat receipt.md
```

Or install it:

```bash
pip install .
doneornot --title "Fix login redirect" --test-cmd "npm test"
```

## What goes in the receipt

- **Evidence summary** — checklist of what was actually recorded
- **Git diff stats** — staged and unstaged, with insertion/deletion totals
- **Changed files & SHA-256 hashes** — so a reviewer can verify file state
- **Test command** — exact command, exit code, duration, output tail
- **Context** — timestamp, repository path, branch, HEAD commit

See [`examples/receipt.example.md`](examples/receipt.example.md) for a real one.

## Options

```text
--repo PATH               git repository to inspect (default: .)
--title TEXT              task title shown in the receipt
--test-cmd CMD            test command to run and record, e.g. "pytest -q"
--out FILE                output file (default: receipt.md)
--timeout SECONDS         test command timeout (default: 600)
--fail-on-test-failure    exit non-zero if tests fail (receipt still written)
```

## Use it in CI / PRs

```bash
doneornot --title "$PR_TITLE" --test-cmd "make test" --fail-on-test-failure
```

Attach `receipt.md` to the PR. Reviewers see evidence first, claims second.

## Why

AI agents are great at sounding finished. Sometimes the tests never ran,
sometimes the diff is empty, sometimes the file that "was updated" wasn't.
DoneOrNot turns completion into observable evidence: final state, not
self-report. Zero changes and missing tests show up as warnings, not silence.

## Roadmap

- Screenshot / page-state snapshots for web tasks
- Before/after state capture (`--before` snapshot, diff against it)
- GitHub Action that posts the receipt as a PR comment
- JSON output for dashboards

## License

MIT — see [LICENSE](LICENSE).
