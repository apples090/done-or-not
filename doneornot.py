#!/usr/bin/env python3
"""DoneOrNot - generate a verifiable evidence receipt for AI agent work.

An agent saying "done" is a claim. This tool collects observable evidence
(git diff stats, test command results, file hashes, timestamps) into a
single receipt.md you can paste into a PR or hand to a reviewer.

It proves evidence exists. It does NOT prove the work is correct.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

__version__ = "0.1.0"
MAX_OUTPUT_CHARS = 4000


def run(cmd: list[str], cwd: Path, timeout: int = 600) -> tuple[int, str, str, float]:
    start = time.monotonic()
    try:
        proc = subprocess.run(
            cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout
        )
        return proc.returncode, proc.stdout, proc.stderr, time.monotonic() - start
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        err = exc.stderr.decode() if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        return 124, out, err + f"\n[timed out after {timeout}s]", time.monotonic() - start
    except FileNotFoundError as exc:
        return 127, "", str(exc), time.monotonic() - start


def git(repo: Path, *args: str) -> tuple[int, str]:
    code, out, _err, _dur = run(["git", "-C", str(repo), *args], cwd=repo)
    # Keep leading spaces: `git status --porcelain` uses column position.
    return code, out.rstrip("\n")


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def changed_files(repo: Path) -> list[tuple[str, str]]:
    """Return [(status_code, relative_path)] from git status --porcelain."""
    code, out = git(repo, "status", "--porcelain")
    if code != 0:
        return []
    entries: list[tuple[str, str]] = []
    for line in out.splitlines():
        if len(line) < 4:
            continue
        status, path = line[:2], line[3:]
        if " -> " in path:  # rename: keep the new path
            path = path.split(" -> ", 1)[1]
        entries.append((status.strip() or "?", path.strip().strip('"')))
    return entries


def diff_totals(repo: Path) -> tuple[int, int, int]:
    """(files, insertions, deletions) across staged + unstaged changes vs HEAD."""
    files: set[str] = set()
    insertions = deletions = 0
    for args in (("diff", "--numstat"), ("diff", "--cached", "--numstat")):
        code, out = git(repo, *args)
        if code != 0:
            continue
        for line in out.splitlines():
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            added, removed, path = parts[0], parts[1], parts[2]
            files.add(path)
            if added.isdigit():
                insertions += int(added)
            if removed.isdigit():
                deletions += int(removed)
    return len(files), insertions, deletions


def tail(text: str, limit: int = MAX_OUTPUT_CHARS) -> str:
    text = text.rstrip()
    if len(text) <= limit:
        return text
    return "[... truncated ...]\n" + text[-limit:]


def build_receipt(repo: Path, title: str, test_cmd: str | None, timeout: int) -> tuple[str, bool]:
    now_utc = datetime.now(timezone.utc)
    now_local = now_utc.astimezone()
    _, branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    _, head = git(repo, "rev-parse", "--short", "HEAD")
    _, diff_stat = git(repo, "diff", "--stat")
    _, staged_stat = git(repo, "diff", "--cached", "--stat")
    branch, head = branch.strip(), head.strip()
    diff_stat, staged_stat = diff_stat.strip(), staged_stat.strip()
    entries = changed_files(repo)
    n_files, insertions, deletions = diff_totals(repo)

    test_block = "_No test command was provided. Evidence is incomplete._"
    test_passed: bool | None = None
    if test_cmd:
        code, out, err, duration = run(
            ["/bin/sh", "-c", test_cmd], cwd=repo, timeout=timeout
        )
        test_passed = code == 0
        combined = tail("\n".join(part for part in (out, err) if part.strip()))
        test_block = (
            f"- Command: `{test_cmd}`\n"
            f"- Exit code: **{code}** ({'passed' if test_passed else 'FAILED'})\n"
            f"- Duration: {duration:.2f}s\n\n"
            f"```text\n{combined or '(no output)'}\n```"
        )

    hash_rows = []
    for status, rel in entries:
        target = repo / rel
        if target.is_file():
            hash_rows.append(f"| {status} | `{rel}` | `{sha256_of(target)[:16]}...` |")
        else:
            hash_rows.append(f"| {status} | `{rel}` | _(deleted or not a file)_ |")
    hash_table = (
        "| Status | File | SHA-256 (first 16) |\n|---|---|---|\n" + "\n".join(hash_rows)
        if hash_rows
        else "_No changed files detected._"
    )

    evidence = []
    evidence.append(f"{'✅' if entries else '⚠️'} Changed files recorded: {len(entries)}")
    evidence.append(
        f"{'✅' if diff_stat or staged_stat else '⚠️'} Diff stats recorded "
        f"({n_files} tracked files, +{insertions} / -{deletions})"
    )
    if test_passed is None:
        evidence.append("⚠️ No test command run")
    elif test_passed:
        evidence.append("✅ Test command passed")
    else:
        evidence.append("❌ Test command FAILED")
    evidence.append("✅ File hashes recorded" if entries else "⚠️ No file hashes")

    receipt = f"""# DoneOrNot Receipt: {title}

> An agent saying "done" is a claim. This receipt is the evidence.
> It proves evidence exists. It does **not** prove the work is correct.

- Generated: {now_local.strftime('%Y-%m-%d %H:%M:%S %Z')} ({now_utc.strftime('%Y-%m-%d %H:%M:%S UTC')})
- Repository: `{repo}`
- Branch: `{branch or '(unknown)'}` · HEAD: `{head or '(unknown)'}`
- Tool: DoneOrNot v{__version__}

## Evidence summary

{chr(10).join('- ' + item for item in evidence)}

## Git diff (unstaged)

```text
{diff_stat or '(no unstaged changes)'}
```

## Git diff (staged)

```text
{staged_stat or '(no staged changes)'}
```

## Changed files & hashes

{hash_table}

## Test command

{test_block}

---
Generated by [DoneOrNot](https://github.com/appless090/done-or-not). Evidence, not promises.
"""
    return receipt, bool(test_passed)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="doneornot",
        description="Generate a verifiable evidence receipt (receipt.md) for AI agent work.",
    )
    parser.add_argument("--repo", default=".", help="Path to the git repository (default: .)")
    parser.add_argument("--title", default="Agent task", help="Task title for the receipt")
    parser.add_argument("--test-cmd", default=None, help='Test command to run, e.g. "pytest -q"')
    parser.add_argument("--out", default="receipt.md", help="Output file (default: receipt.md)")
    parser.add_argument("--timeout", type=int, default=600, help="Test command timeout in seconds")
    parser.add_argument(
        "--fail-on-test-failure",
        action="store_true",
        help="Exit non-zero if the test command fails (receipt is still written)",
    )
    parser.add_argument("--version", action="version", version=f"doneornot {__version__}")
    args = parser.parse_args(argv)

    repo = Path(args.repo).expanduser().resolve()
    if not repo.is_dir():
        print(f"error: repo path does not exist: {repo}", file=sys.stderr)
        return 2
    code, _ = git(repo, "rev-parse", "--git-dir")
    if code != 0:
        print(f"error: not a git repository: {repo}", file=sys.stderr)
        return 2

    receipt, test_passed = build_receipt(repo, args.title, args.test_cmd, args.timeout)
    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = Path.cwd() / out_path
    out_path.write_text(receipt, encoding="utf-8")
    print(f"Receipt written to {out_path}")
    if args.fail_on_test_failure and args.test_cmd and not test_passed:
        print("Test command failed.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
