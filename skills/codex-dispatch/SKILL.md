---
name: codex-dispatch
description: Dispatch scoped analysis, image labeling, or engineering work from Antigravity to the local Codex CLI and independently verify the result. Load before running codex exec.
---

# Codex dispatch

## 1. Model and parameter rules

Use `codex` on `PATH`. Set the model, reasoning effort, and sandbox on every invocation.
Otherwise `~/.codex/config.toml` can silently select a different model, `xhigh` effort, or `danger-full-access`.

| Assignment | Flags |
| --- | --- |
| Inventory, log triage, labeling, read-only analysis | `-m gpt-6.2-sol -c model_reasoning_effort=high -s read-only` |
| Mechanical batch edits or tests that write files | `-m gpt-6.2-sol -c model_reasoning_effort=high -s workspace-write` |
| Features, refactoring, debugging, test authoring | `-m gpt-6.2-astra -c model_reasoning_effort=high -s workspace-write` |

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
codex exec -m gpt-6.2-astra -c model_reasoning_effort=high -s workspace-write -C "/work/project" --color never -o "/tmp/codex_out_export.md" "Read /tmp/codex_brief_export.md, implement the change, and run its verification commands."
```

Use `--add-dir` only for an additional authorized writable directory. Use `--skip-git-repo-check` for an intentional non-Git workspace. Verify its resulting files directly.

### D. Multi-turn follow-up

Use the `codex exec resume --last` form when the most recent session in the workspace is the intended one. Put parent execution options before `resume`. For concurrent jobs, replace `--last` with the recorded session ID.

```sh
codex exec -m gpt-6.2-astra -c model_reasoning_effort=high -s workspace-write -C "/work/project" --color never -o "/tmp/codex_out_followup.md" resume --last "Recheck empty exports against the acceptance criteria and report the observed result."
```

After inspecting `git diff`, a fresh coding dispatch with the failing case and a narrow rework brief is usually easier to review.

### E. Windows PowerShell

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
Request changed paths or record IDs, observed results, and unresolved cases.
```

## 5. Acceptance and human translation

Read the `-o` report and check the exit status. Compare the report with `git status --short`, `git diff`, and new files, or with source records for read-only work. Verify the architectural constraints and rerun a decisive test or inspect a sample of labels. Fix tiny polish directly. Dispatch substantive rework with a concrete failing example, then verify again. Explain the accepted outcome, evidence, and remaining limits in the user's language.

## 6. References

- Adapt a [worked brief](./references/brief-examples.md) for a refactor, image batch, or inventory.
- Check [local model presets](./references/model-presets.md) when changing model or effort.
