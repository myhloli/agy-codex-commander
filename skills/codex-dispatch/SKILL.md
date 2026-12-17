---
name: codex-dispatch
description: Dispatch analysis, image labeling, and engineering work from Antigravity to the local Codex CLI. Run the default gpt-6.3-astra xhigh pre-commit review, triage findings, and verify fixes. Load before running codex exec.
---

# Codex dispatch

## 1. Model and parameter rules

Use `codex` on `PATH`. Set the model, reasoning effort, and sandbox on every invocation.
Otherwise `~/.codex/config.toml` or a model's built-in default (for example, `medium` on `gpt-6.3-astra`) can silently select a different model, effort, or sandbox such as `danger-full-access`.

| Assignment | Flags |
| --- | --- |
| Inventory, log triage, labeling, read-only analysis | `-m gpt-6.2-sol -c model_reasoning_effort=high -s read-only` |
| Mechanical batch edits or tests that write files | `-m gpt-6.2-sol -c model_reasoning_effort=high -s workspace-write` |
| Features, refactoring, debugging, test authoring, technical docs, review fixes | `-m gpt-6.3-astra -c model_reasoning_effort=high -s workspace-write` |
| Pre-commit review (default-on) | `-m gpt-6.3-astra -c review_model=gpt-6.3-astra -c model_reasoning_effort=xhigh -s read-only` |

Use `read-only` when the worker only needs to return a report. Use `workspace-write` for scoped changes.
Reserve `danger-full-access` for work with explicit justification and authorization for that access.

## 2. Command hygiene

- Start with the host tool's sandbox enabled. If network or Codex home access blocks startup, identify the denied resource. Where the host permits an approved sandbox bypass, retry the same command with the same task summary and disclose the access needed in the permission request. Keep the worker's explicit `-s` setting.
- Start the command directly with `codex exec` so an existing “Always allow codex exec” prefix grant can match. Keep shell substitutions, backticks, environment variables, pipes, command chains, and heredocs out of the command.
- Write long briefs with `write_file` to a literal absolute path, such as `/tmp/codex_brief_export.md` on macOS/Linux. On Windows resolve the OS temp or conversation scratch directory first. Give each job distinct brief and output names.
- Use `--color never` and `-o` with a literal output path. Never pass `--ephemeral`. Retain the local JSONL rollouts in `~/.codex/sessions/` for usage trackers such as CC Switch and for session audits.
- For writable jobs, resolve the physical workspace first with `pwd -P` or `realpath`. Pass that literal path to `-C`. Symlink components can cause the sandbox to reject the writable root.
- Launch non-trivial work asynchronously. Where available, set `WaitMsBeforeAsync` to 500 or 5000 and `NotificationTimeoutSeconds` to 300. Resume on the completion notification and inspect the exit status and output.

## 3. Invocation templates

Replace the example paths with existing absolute paths. Each command is a single shell invocation.

### A. Read-only analysis or repository survey

```sh
codex exec -m gpt-6.2-sol -c model_reasoning_effort=high -s read-only -C "/work/project" --color never -o "/tmp/codex_out_survey.md" "Read /tmp/codex_brief_survey.md and return the requested inventory."
```

### B. Visual analysis and structured labeling

```sh
codex exec -m gpt-6.2-sol -c model_reasoning_effort=high -s read-only -C "/work/images" --skip-git-repo-check --color never -o "/tmp/codex_out_labels.md" --output-schema "/work/images/labels.schema.json" -i "/work/images/001.png" -i "/work/images/002.png" "Read /tmp/codex_brief_labels.md and label 001.png then 002.png in attachment order."
```

Repeat `-i` for each image. Omit `--output-schema` for free-form findings. For large batches, shard by stable image ID, use separate reports, and verify ID coverage and uniqueness before combining the records.

### C. Coding, refactoring, and debugging

```sh
codex exec -m gpt-6.3-astra -c model_reasoning_effort=high -s workspace-write -C "/work/project" --color never -o "/tmp/codex_out_export.md" "Read /tmp/codex_brief_export.md, implement the change, and run its verification commands."
```

Use `--add-dir` only for an additional authorized writable directory. Use `--skip-git-repo-check` for an intentional non-Git workspace. Verify its resulting files directly.

### D. Pre-commit code review (default-on)

Put all parent `codex exec` options before `review`. Native review gives a configured `review_model` precedence over `-m`, so pin both. To review staged, unstaged, and untracked changes before a commit, run:

```sh
codex exec -m gpt-6.3-astra -c review_model=gpt-6.3-astra -c model_reasoning_effort=xhigh -s read-only -C "/work/project" --color never -o "/tmp/codex_out_review.md" review --uncommitted
```

`review --base <branch>` compares the merge base to the working tree. A committed-only branch review requires a clean worktree for this command. On a dirty worktree, use the custom review template below with a brief that requests `git diff <merge-base>..HEAD`, using the merge-base commit for the chosen branch.

```sh
codex exec -m gpt-6.3-astra -c review_model=gpt-6.3-astra -c model_reasoning_effort=xhigh -s read-only -C "/work/project" --color never -o "/tmp/codex_out_review.md" review --base main
```

PowerShell uses the same argument order. Substitute quoted absolute Windows paths for the workspace and report. Give follow-up reports distinct names and omit `--ephemeral` to retain session history.

The CLI rejects a positional `[PROMPT]` with any of `--uncommitted`, `--base <BRANCH>`, or `--commit <SHA>`. For custom instructions, describe the diff scope in the brief and use the prompt alone:

```sh
codex exec -m gpt-6.3-astra -c review_model=gpt-6.3-astra -c model_reasoning_effort=xhigh -s read-only -C "/work/project" --color never -o "/tmp/codex_out_custom_review.md" review "Read /tmp/codex_brief_review.md and review the changes it identifies."
```

Outside Git, list changed files and expected behavior in the brief and supply baseline copies when available. Review those files directly:

```sh
codex exec -m gpt-6.3-astra -c model_reasoning_effort=xhigh -s read-only --skip-git-repo-check -C "/work/project" --color never -o "/tmp/codex_out_files.md" "Read /tmp/codex_brief_review.md and review the listed files."
```

### E. Multi-turn follow-up

Use the `codex exec resume --last` form when the most recent session in the workspace is the intended one. Put parent execution options before `resume`. For concurrent jobs, replace `--last` with the recorded session ID.

```sh
codex exec -m gpt-6.3-astra -c model_reasoning_effort=high -s workspace-write -C "/work/project" --color never -o "/tmp/codex_out_followup.md" resume --last "Recheck empty exports against the acceptance criteria and report the observed result."
```

After inspecting `git diff`, a fresh coding dispatch with the failing case and a narrow rework brief is usually easier to review.

### F. Windows PowerShell

Quote paths with spaces. Substitute the actual absolute temp path directly. Use literal backslashes in PowerShell or forward slashes where accepted. Escape backslashes when storing a path in JSON.

```powershell
codex exec -m gpt-6.2-sol -c model_reasoning_effort=high -s read-only -C "C:\Work\Sample Project" --color never -o "C:\Temp\codex_out_survey.md" "Read C:\Temp\codex_brief_survey.md and report your findings."
```

## 4. Commander brief template

```markdown
## Goal
Describe the observable outcome or decision.
## Context & Relevant Files
Identify the entry point, inputs, relevant paths, and baseline behavior.
## Concrete Requirements
Specify behavior, edge cases, and artifacts to produce.
## Constraints
List the allowed writes, architectural constraints, and files to leave alone.
## Verification Required
Give the exact commands or sampling procedure and the expected observations.
## Final Report Format
Request changed paths or record IDs, observed results, concise rationale or caveats, and unresolved cases—evidence-first and free of conversational filler.
```

## 5. Pre-commit review triage, fix, and acceptance

1. Check the worker exit status and `-o` report. Inspect `git status --short`, staged and unstaged diffs, and new files. Rerun a decisive test or spot-check labels against source records. Never treat a fluent summary as proof without inspecting the underlying diff or outputs.
2. When code is ready for commit, run the read-only Astra xhigh `review --uncommitted` from §3.D unless the user explicitly asks to skip it. Check that the review completed and read its report.
3. As Antigravity's active model, trace each finding through the source, callers, and tests. Classify a confirmed defect requiring correction as **must-fix**, a real but nonessential improvement as **optional/defer**, and an unsupported claim as a **false positive**. Record the evidence for each decision.
4. Before dispatch, match each real finding to the hunks authorized for this commit. Compare `git diff --cached` with `git diff` even within the same file; when the index differs from the worktree, verify that staged hunks do not depend on unstaged edits. Leave unrelated unstaged and untracked work untouched and report any findings there separately.
5. Dispatch in-scope must-fixes to Astra high in `workspace-write` with a brief identifying the authorized hunks (§3.C and §4). After repairs, verify the final intended hunks and tests. Check `git diff --cached` before commit to confirm it contains the intended fixes and only authorized changes. After substantive fixes, rerun the xhigh review and triage again until the intended commit has zero must-fix items.
6. In the user's language, summarize what was fixed and how it was verified. Verified plain-language explanations from `gpt-6.3-astra` can be reused or refined, but omit raw transcripts and unverified review logs; give a brief reason for each dismissal or deferral.

## 6. References

- Adapt a [worked brief](./references/brief-examples.md) for a refactor, image batch, inventory, or must-fix review finding.
- Check [local model presets](./references/model-presets.md) when changing model or effort.
