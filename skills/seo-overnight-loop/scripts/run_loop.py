#!/usr/bin/env python3
"""Autonomous SEO + AEO keep/revert optimization loop runner.

Wraps Claude Code (or any CLI coding agent) around loop_scorer.py with a strict git
keep/revert latch:
  1. Scores the baseline site (0.00 to 100.00 across 10 SEO + AEO pillars).
  2. Each round asks the coding agent to make ONE surgical SEO/AEO improvement targeting
     a specific ranked gap (and shows recent reverts so it avoids repeating mistakes).
  3. Rebuilds the site (--build-cmd), runs any integrity gate (--verify-cmd), and re-scores.
  4. KEEP: commits on the working branch ONLY if all hard guardrails pass AND score improves.
  5. REVERT: saves the rejected diff, restores clean git HEAD, and logs the exact reason.

Saves verbatim Claude stream-json logs (sessions/round-NNN.jsonl + round-NNN.meta.json),
rounds.jsonl, kept-fixes.diff, reverted-diffs/, and a final report.md.

Python 3.9+ standard library only. MIT licensed.
"""

from __future__ import annotations

import argparse
import json
import os
import shlex
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import loop_scorer  # noqa: E402


def run_shell(cmd: str, cwd: Path, env: dict[str, str] | None = None, timeout: int = 300) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        shell=True,
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def git(args: list[str], cwd: Path, check: bool = True) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
    )
    if check and proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {proc.stderr.strip() or proc.stdout.strip()}")
    return proc


def ensure_safe_git_repo(repo: Path, allow_main: bool, allow_dirty: bool) -> tuple[str, str]:
    branch = git(["rev-parse", "--abbrev-ref", "HEAD"], repo).stdout.strip()
    if not allow_main and branch in ("main", "master"):
        raise RuntimeError(
            f"Refusing to run autonomous edits on protected branch '{branch}'. "
            "Create a feature branch first (e.g. git checkout -b seo-overnight-loop) or pass --allow-main."
        )
    status = git(["status", "--porcelain"], repo).stdout.strip()
    if not allow_dirty and status:
        raise RuntimeError(
            "Working tree has uncommitted changes. Commit or stash them before starting the loop, or pass --allow-dirty."
        )
    head = git(["rev-parse", "--short", "HEAD"], repo).stdout.strip()
    return branch, head


def revert_working_tree(repo: Path) -> None:
    git(["checkout", "--", "."], repo, check=False)
    git(["clean", "-fd"], repo, check=False)


def build_round_prompt(
    *,
    round_num: int,
    total_rounds: int,
    origin: str,
    current_report: dict[str, Any],
    recent_rounds: list[dict[str, Any]],
    extra_instructions: str = "",
) -> str:
    gaps_lines = []
    for i, g in enumerate(current_report.get("gaps", [])[:8], 1):
        sample = ", ".join(str(x) for x in g["pages"][:6])
        gaps_lines.append(f"{i}. [{g['pillar']}] {g['gap']} (targets: {sample})")

    recent_lines = []
    for r in recent_rounds[-6:]:
        tail = f" -> {r['revert_reason']}" if r["verdict"] == "REVERT" else f" (commit {r.get('commit_hash', '')})"
        recent_lines.append(
            f"- Round {r['round']}: {r['verdict']} ({r['before_score']:.2f} -> {r['after_score']:.2f}, "
            f"delta {r['delta']:+.2f}) | {r['hypothesis']}{tail}"
        )

    pillars_str = ", ".join(f"{k}={v:.2f}/10" for k, v in current_report["pillars"].items())
    prompt = [
        f"You are running autonomous SEO + AEO optimization Round {round_num} of {total_rounds} for {origin}.",
        f"Current verified score: {current_report['total_score']:.2f} / 100.00.",
        f"Pillars: {pillars_str}",
        "",
        "Top remaining gaps from the deterministic scorer:",
        *(gaps_lines or ["(No obvious gaps left; look for fine-grained schema, alt text, AEO clarity, or internal linking improvements.)"]),
        "",
    ]
    if recent_lines:
        prompt.extend(["Recent rounds (learn from any REVERT reasons; do NOT repeat a failed approach):", *recent_lines, ""])

    prompt.extend([
        "Strict rules for this round:",
        "1. Pick ONE focused, high-leverage SEO or AEO fix (typically ONE page, ONE template/component, or ONE sitewide file like robots.txt / llms.txt / ld.js). Never shotgun unrelated edits.",
        "2. Inspect the relevant source files first before editing so you follow the site's exact conventions and constraints.",
        "3. Never use em dashes (U+2014). Never add external links, banned JSON-LD types (Review, AggregateRating, Person), fake facts, or AI-cliche filler words.",
        "4. If adding FAQPage JSON-LD, every question and answer MUST also appear verbatim in visible HTML on that page.",
        "5. Do NOT run git commit or git reset yourself; the loop harness handles building, scoring, committing, or reverting.",
        "6. End your final response with ONE single line starting with `HYPOTHESIS:` followed by a crisp <=120 char summary of the exact change you made.",
    ])
    if extra_instructions:
        prompt.extend(["", "Site-specific constraints:", extra_instructions.strip()])
    return "\n".join(prompt) + "\n"


def extract_hypothesis_from_stream(stream_path: Path, fallback: str) -> str:
    texts: list[str] = []
    if stream_path.exists():
        for raw in stream_path.read_text(encoding="utf-8", errors="replace").splitlines():
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if obj.get("type") == "assistant":
                for c in obj.get("message", {}).get("content", []) or []:
                    if c.get("type") == "text" and c.get("text"):
                        texts.append(str(c["text"]))
            elif obj.get("type") == "result" and obj.get("result"):
                texts.append(str(obj["result"]))
    combined = "\n".join(texts)
    for line in reversed(combined.splitlines()):
        stripped = line.strip()
        if stripped.upper().startswith("HYPOTHESIS:"):
            val = stripped.split(":", 1)[1].strip()
            if val:
                return val[:140]
    return fallback


def invoke_claude(
    *,
    repo: Path,
    prompt_text: str,
    session_jsonl: Path,
    prompt_file: Path,
    model: str,
    timeout: int,
    max_turns: int,
) -> tuple[int, str]:
    prompt_file.parent.mkdir(parents=True, exist_ok=True)
    prompt_file.write_text(prompt_text, encoding="utf-8")
    session_jsonl.parent.mkdir(parents=True, exist_ok=True)

    meta_file = session_jsonl.with_suffix(".meta.json")
    rel_prompt = os.path.relpath(prompt_file, session_jsonl.parent.parent)
    meta_file.write_text(
        json.dumps({"prompt_file": rel_prompt, "model": model, "created_at": datetime.now(timezone.utc).isoformat()}, indent=2) + "\n",
        encoding="utf-8",
    )

    env = dict(os.environ)
    # Default to local Claude CLI subscription unless caller explicitly keeps API key
    if not env.get("SEO_LOOP_USE_API_KEY"):
        env.pop("ANTHROPIC_API_KEY", None)

    cmd = [
        "claude",
        "-p",
        "--model",
        model,
        "--permission-mode",
        "acceptEdits",
        "--output-format",
        "stream-json",
        "--verbose",
        "--max-turns",
        str(max_turns),
    ]
    with session_jsonl.open("w", encoding="utf-8") as out_f:
        proc = subprocess.run(
            cmd,
            input=prompt_text,
            cwd=str(repo),
            env=env,
            stdout=out_f,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout,
        )
    return proc.returncode, proc.stderr.strip()


def write_summary_report(
    *,
    out_dir: Path,
    origin: str,
    branch: str,
    base_commit: str,
    final_commit: str,
    baseline: dict[str, Any],
    final_report: dict[str, Any],
    rounds: list[dict[str, Any]],
) -> None:
    kept = [r for r in rounds if r["verdict"] == "KEEP"]
    reverted = [r for r in rounds if r["verdict"] == "REVERT"]
    noops = [r for r in rounds if r["verdict"] == "NOOP"]
    delta_total = round(final_report["total_score"] - baseline["total_score"], 2)

    summary = {
        "origin": origin,
        "branch": branch,
        "base_commit": base_commit,
        "final_commit": final_commit,
        "rounds_executed": len(rounds),
        "kept_count": len(kept),
        "reverted_count": len(reverted),
        "noop_count": len(noops),
        "baseline_score": baseline["total_score"],
        "final_score": final_report["total_score"],
        "score_delta": delta_total,
        "baseline_pillars": baseline["pillars"],
        "final_pillars": final_report["pillars"],
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    md = [
        f"# Overnight Autonomous SEO + AEO Loop Report: {origin}",
        "",
        f"- **Branch:** `{branch}` (`{base_commit}` -> `{final_commit}`)",
        f"- **Score:** `{baseline['total_score']:.2f}` -> **`{final_report['total_score']:.2f}` / 100.00** (`{delta_total:+.2f}`)",
        f"- **Rounds executed:** `{len(rounds)}` (`{len(kept)}` KEPT, `{len(reverted)}` REVERTED, `{len(noops)}` NOOP)",
        "",
        "## Pillar Breakdown",
        "",
        "| Pillar | Before | After | Delta |",
        "| --- | ---: | ---: | ---: |",
    ]
    for k in baseline["pillars"]:
        b = baseline["pillars"][k]
        a = final_report["pillars"][k]
        md.append(f"| `{k}` | {b:.2f} | {a:.2f} | {a - b:+.2f} |")

    md.extend([
        "",
        "## Round Log",
        "",
        "| Round | Verdict | Before | After | Delta | Hypothesis / Reason |",
        "| ---: | --- | ---: | ---: | ---: | --- |",
    ])
    for r in rounds:
        detail = r["hypothesis"]
        if r["verdict"] == "REVERT" and r.get("revert_reason"):
            detail = f"{detail} [REVERTED: {r['revert_reason']}]"
        md.append(
            f"| {r['round']} | **{r['verdict']}** | {r['before_score']:.2f} | {r['after_score']:.2f} | "
            f"{r['delta']:+.2f} | {detail} |"
        )
    (out_dir / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run an autonomous git keep/revert SEO + AEO optimization loop.")
    ap.add_argument("--repo", required=True, help="Path to local website git repository")
    ap.add_argument("--dist", required=True, help="Path to built static output dir (absolute or relative to --repo)")
    ap.add_argument("--origin", required=True, help="Canonical site origin (e.g. https://example.com)")
    ap.add_argument("--build-cmd", required=True, help="Command to rebuild site inside --repo (e.g. 'npx astro build')")
    ap.add_argument("--verify-cmd", help="Optional site integrity gate run inside --repo (e.g. 'npm run check')")
    ap.add_argument("--out", required=True, help="Output directory for logs, rounds.jsonl, diffs, and report.md")
    ap.add_argument("--rounds", type=int, default=20, help="Maximum number of rounds to execute (default 20)")
    ap.add_argument("--min-delta", type=float, default=0.01, help="Minimum score gain required to KEEP (default 0.01)")
    ap.add_argument("--target-score", type=float, default=99.5, help="Stop early once score reaches this target")
    ap.add_argument("--max-consecutive-reverts", type=int, default=8, help="Stop early after N consecutive reverts/noops")
    ap.add_argument("--model", default="sonnet", help="Claude CLI model alias (default sonnet)")
    ap.add_argument("--max-turns", type=int, default=12, help="Max agent tool turns per round (default 12)")
    ap.add_argument("--agent-timeout", type=int, default=240, help="Seconds per agent round (default 240)")
    ap.add_argument("--build-timeout", type=int, default=180, help="Seconds per build command (default 180)")
    ap.add_argument("--extra-instructions", default="", help="Optional site-specific constraints appended to prompt")
    ap.add_argument("--allow-main", action="store_true", help="Allow running on main/master branch")
    ap.add_argument("--allow-dirty", action="store_true", help="Allow starting with uncommitted changes")
    args = ap.parse_args(argv)

    repo = Path(args.repo).resolve()
    dist = Path(args.dist)
    if not dist.is_absolute():
        dist = (repo / dist).resolve()
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    sessions_dir = out_dir / "sessions"
    prompts_dir = out_dir / "prompts"
    reverted_dir = out_dir / "reverted-diffs"
    for d in (sessions_dir, prompts_dir, reverted_dir):
        d.mkdir(parents=True, exist_ok=True)

    branch, base_commit = ensure_safe_git_repo(repo, allow_main=args.allow_main, allow_dirty=args.allow_dirty)

    # Ensure baseline build exists and score baseline
    print(f"[seo-loop] Baseline build: {args.build_cmd}", flush=True)
    b0 = run_shell(args.build_cmd, cwd=repo, timeout=args.build_timeout)
    if b0.returncode != 0:
        raise RuntimeError(f"Baseline build failed (exit {b0.returncode}):\n{b0.stderr[-1200:]}")

    current = loop_scorer.score_site(
        dist=str(dist),
        origin=args.origin,
        verify_cmd=args.verify_cmd,
        verify_cwd=str(repo),
    )
    baseline = current
    (out_dir / "baseline.json").write_text(json.dumps(baseline, indent=2) + "\n", encoding="utf-8")
    print(loop_scorer.format_report(baseline), flush=True)

    rounds_log = out_dir / "rounds.jsonl"
    combined_stream = out_dir / "claude-run-stream.jsonl"
    rounds: list[dict[str, Any]] = []
    consecutive_misses = 0

    for r in range(1, args.rounds + 1):
        if current["total_score"] >= args.target_score:
            print(f"[seo-loop] Reached target score {current['total_score']:.2f} >= {args.target_score:.2f}. Stopping.", flush=True)
            break
        if consecutive_misses >= args.max_consecutive_reverts:
            print(f"[seo-loop] Stopping after {consecutive_misses} consecutive non-kept rounds.", flush=True)
            break

        t0 = time.monotonic()
        before_score = current["total_score"]
        before_pillars = dict(current["pillars"])
        target_pillar = current["gaps"][0]["pillar"] if current["gaps"] else "general"
        prompt_text = build_round_prompt(
            round_num=r,
            total_rounds=args.rounds,
            origin=args.origin,
            current_report=current,
            recent_rounds=rounds,
            extra_instructions=args.extra_instructions,
        )
        session_file = sessions_dir / f"round-{r:03d}.jsonl"
        prompt_file = prompts_dir / f"round-{r:03d}.txt"

        print(f"\n[seo-loop] === Round {r}/{args.rounds} | start={before_score:.2f} | top_gap={target_pillar} ===", flush=True)
        try:
            rc, stderr = invoke_claude(
                repo=repo,
                prompt_text=prompt_text,
                session_jsonl=session_file,
                prompt_file=prompt_file,
                model=args.model,
                timeout=args.agent_timeout,
                max_turns=args.max_turns,
            )
        except subprocess.TimeoutExpired:
            rc, stderr = 124, "agent_timeout"

        if session_file.exists():
            with combined_stream.open("a", encoding="utf-8") as cf:
                cf.write(session_file.read_text(encoding="utf-8", errors="replace"))

        hypothesis = extract_hypothesis_from_stream(session_file, fallback=f"Round {r} {target_pillar} optimization")
        changed_raw = git(["status", "--porcelain"], repo).stdout.strip()
        files_changed = [line[3:].strip() for line in changed_raw.splitlines() if line.strip()]

        verdict = "REVERT"
        revert_reason = ""
        commit_hash = ""
        after_score = before_score
        after_pillars = dict(before_pillars)
        guardrails_passed = True

        if not files_changed:
            verdict = "NOOP"
            revert_reason = f"no_files_changed (agent_exit={rc})"
            consecutive_misses += 1
        else:
            # Build
            try:
                b = run_shell(args.build_cmd, cwd=repo, timeout=args.build_timeout)
                build_ok = b.returncode == 0
                build_err = (b.stderr or b.stdout)[-400:].strip()
            except subprocess.TimeoutExpired:
                build_ok = False
                build_err = "build_timeout"

            if not build_ok:
                verdict = "REVERT"
                revert_reason = f"build_failed: {build_err.splitlines()[-1] if build_err else 'non-zero exit'}"
                guardrails_passed = False
            else:
                scored = loop_scorer.score_site(
                    dist=str(dist),
                    origin=args.origin,
                    verify_cmd=args.verify_cmd,
                    verify_cwd=str(repo),
                )
                after_score = scored["total_score"]
                after_pillars = dict(scored["pillars"])
                guardrails_passed = scored["guardrails_passed"]
                delta = round(after_score - before_score, 2)

                if not guardrails_passed:
                    verdict = "REVERT"
                    verify_tail = ""
                    if scored.get("verify_cmd") and not scored["verify_cmd"]["passed"]:
                        verify_tail = " | " + (scored["verify_cmd"]["stderr_tail"] or scored["verify_cmd"]["stdout_tail"]).splitlines()[-1][:140]
                    revert_reason = "; ".join(scored["guardrail_failures"]) + verify_tail
                elif delta < args.min_delta:
                    verdict = "REVERT"
                    revert_reason = f"insufficient_gain (delta={delta:+.2f} < {args.min_delta:.2f})"
                else:
                    verdict = "KEEP"
                    git(["add", "-A"], repo)
                    git(["commit", "-m", f"seo-loop(r{r:03d}): {hypothesis[:72]}"], repo)
                    commit_hash = git(["rev-parse", "--short", "HEAD"], repo).stdout.strip()
                    current = scored
                    consecutive_misses = 0

            if verdict == "REVERT":
                diff_text = git(["diff"], repo, check=False).stdout
                untracked = [f for f in files_changed if not git(["ls-files", "--error-unmatch", f], repo, check=False).returncode == 0]
                if untracked:
                    diff_text += f"\n# Untracked files reverted: {', '.join(untracked)}\n"
                (reverted_dir / f"round-{r:03d}.diff").write_text(diff_text, encoding="utf-8")
                revert_working_tree(repo)
                # Rebuild clean HEAD dist so next round starts from exact verified dist
                run_shell(args.build_cmd, cwd=repo, timeout=args.build_timeout)
                consecutive_misses += 1

        record = {
            "round": r,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "verdict": verdict,
            "hypothesis": hypothesis,
            "target_pillar": target_pillar,
            "before_score": before_score,
            "after_score": after_score,
            "delta": round(after_score - before_score, 2),
            "guardrails_passed": guardrails_passed,
            "commit_hash": commit_hash,
            "revert_reason": revert_reason,
            "files_changed": files_changed,
            "pillars_before": before_pillars,
            "pillars_after": after_pillars,
            "session_file": f"sessions/round-{r:03d}.jsonl",
            "duration_sec": round(time.monotonic() - t0, 1),
        }
        rounds.append(record)
        with rounds_log.open("a", encoding="utf-8") as rf:
            rf.write(json.dumps(record) + "\n")

        print(
            f"[seo-loop] Round {r}: {verdict} | {before_score:.2f} -> {after_score:.2f} ({record['delta']:+.2f}) "
            f"| {hypothesis}" + (f" | REVERT: {revert_reason}" if revert_reason else f" | commit {commit_hash}"),
            flush=True,
        )

    final_commit = git(["rev-parse", "--short", "HEAD"], repo).stdout.strip()
    kept_diff = git(["diff", f"{base_commit}..{final_commit}"], repo, check=False).stdout
    (out_dir / "kept-fixes.diff").write_text(kept_diff, encoding="utf-8")
    (out_dir / "final.json").write_text(json.dumps(current, indent=2) + "\n", encoding="utf-8")

    write_summary_report(
        out_dir=out_dir,
        origin=args.origin,
        branch=branch,
        base_commit=base_commit,
        final_commit=final_commit,
        baseline=baseline,
        final_report=current,
        rounds=rounds,
    )
    print(f"\n[seo-loop] COMPLETE: {baseline['total_score']:.2f} -> {current['total_score']:.2f} ({len(rounds)} rounds)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
