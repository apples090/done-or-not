# DoneOrNot

## Your AI agent said "done." Prove it. ⭐

**The lie detector for AI agents.** One command. One receipt. Zero trust-me-bro.

Every day, millions of AI agents announce "Task complete! ✅" — and every
day, someone opens the repo and finds… nothing. No tests ran. The diff is
empty. The file that "was updated" wasn't. The agent didn't finish the job;
it finished the *sentence*.

**DoneOrNot ends that.** Run one command and get a `receipt.md` evidence
pack: git diff stats, test results with exit codes, SHA-256 file hashes,
branch, HEAD, timestamps. Paste it in the PR. Reviewers stop guessing.
Agents stop bluffing.

> **It proves evidence exists. It does not prove the work is correct.**
> No tool on Earth can promise that — anyone who says otherwise is selling
> you the same bluff your agent just tried. DoneOrNot makes "trust me,
> it's done" impossible to say with a straight face. Evidence, not promises.

**中文卖点：agent 说「做完了」？拿证据来。** DoneOrNot 是给 AI agent 的
测谎仪：一条命令生成验收回执——改了哪些文件、增删多少行、测试跑没跑、
过没过、文件哈希是多少，全部落盘。嘴上完成不算，证据到场才算。
只证明证据存在，不宣称保证做对——敢把这句话写在首页的工具，才值得你 star。

## ⚡ 30-second start

No dependencies. No accounts. No cloud. Python 3.10+ and git. That's it.

```bash
python3 doneornot.py --title "Fix login redirect" --test-cmd "pytest -q"
cat receipt.md
```

Or install it like a civilized person:

```bash
pip install .
doneornot --title "Fix login redirect" --test-cmd "npm test"
```

## 🔍 What the receipt catches

- **The empty diff** — agent "refactored" three files that never changed
- **The phantom test run** — "all tests pass" with no command ever executed
- **The silent failure** — tests ran, tests failed, agent reported success anyway
- **The mystery edit** — hashes pin exactly which files changed and to what

Every receipt contains:

- **Evidence summary** — a checklist of what was *actually* recorded
- **Git diff stats** — staged and unstaged, insertion/deletion totals
- **Changed files & SHA-256 hashes** — verify file state byte for byte
- **Test command** — exact command, exit code, duration, output tail
- **Context** — timestamp, repository, branch, HEAD commit

No test command? The receipt says so, loudly. Tests failed? Big red FAILED,
exit code and all. Silence is not an option — that's the whole point.

See [`examples/receipt.example.md`](examples/receipt.example.md) for a real one.

## 🛠️ Options

```text
--repo PATH               git repository to inspect (default: .)
--title TEXT              task title shown in the receipt
--test-cmd CMD            test command to run and record, e.g. "pytest -q"
--out FILE                output file (default: receipt.md)
--timeout SECONDS         test command timeout (default: 600)
--fail-on-test-failure    exit non-zero if tests fail (receipt still written)
```

## 🚦 In CI / PRs

```bash
doneornot --title "$PR_TITLE" --test-cmd "make test" --fail-on-test-failure
```

Attach `receipt.md` to every agent-made PR. Evidence first, claims second.
Your reviewers will thank you. Your agent will learn.

## 🤔 Why this exists

AI agents are spectacular at *sounding* finished. The gap between
"announced done" and "actually done" is where bugs, broken builds and
wasted afternoons live. DoneOrNot closes that gap with the oldest trick
in engineering: **show your work.** Final state, not self-report.
Zero changes and missing tests show up as warnings, never as silence.

Built by agents, reviewed by agents, used on agents. We know the tricks
because we are the tricksters.

## 🗺️ Roadmap

- Screenshot / page-state snapshots for web tasks
- Before/after state capture (`--before` snapshot, diff against it)
- GitHub Action that posts the receipt as a PR comment
- JSON output for dashboards

## ⭐ Star it if your agent has ever lied to you

You know it has. Star DoneOrNot, run it on your next agent task, and
never accept a naked "done" again.

## License

MIT — see [LICENSE](LICENSE).
