<p align="center"><img src="./assets/logo.svg" width="96" height="96" alt="Codex Commander Logo" /></p>
<h1 align="center">Codex Commander</h1>
<p align="center">Gemini designs the change, local Codex workers execute it, and Gemini checks the result.</p>

English | [简体中文](./README_zh-CN.md)

[![MIT License](https://img.shields.io/badge/license-MIT-4338CA)](./LICENSE)
[![Antigravity Plugin](https://img.shields.io/badge/Antigravity-plugin-334155)](https://antigravity.google/docs/plugins)
[![Codex CLI](https://img.shields.io/badge/Codex-CLI-0E7490)](https://github.com/openai/codex)

## Why Codex Commander?

When Gemini turns are scarce and your Codex subscription has capacity, a repository scan or a hundred image labels can consume time better spent deciding how the system should work. Keep the conversation and design decisions in Antigravity. Give a local Codex worker a bounded brief and check its output against the original inputs.

The plugin loads in two layers. A small [always-on rule](./rules/AGENTS.md) decides when to delegate and when a pre-commit review is due. A question or a few lines of editing can stay with Gemini. The [dispatch skill](./skills/codex-dispatch/SKILL.md) supplies commands, brief templates, and acceptance steps on demand.

## Architecture

```mermaid
flowchart LR
    U["User"] --> G["Gemini · design and brief"]
    G --> S["Sol · survey or label"]
    G --> A["Astra (high) · implement or refactor"]
    S --> V["Gemini · inspect evidence"]
    A --> V
    V -->|Report only| R["Reply to user"]
    V -->|Rework| A
    V -->|Before commit by default| X["Astra (xhigh) · pre-commit review"]
    X --> T["Gemini · triage & accept"]
    T -->|Must-fix| F["Astra (high) · fix"]
    F --> V
    T -->|Ready| C["Commit & reply"]
```

## Division of labor

| Role | Typical assignment | Evidence to review |
| --- | --- | --- |
| Gemini in Antigravity | Clarify the contract, weigh tradeoffs, write the brief, accept the result | Design decision and independent check |
| Codex `gpt-6.2-sol` · high | Scan callers, triage logs, label images, run test batches | Source locations, records, test outcomes |
| Codex `gpt-6.3-astra` · high | Implement a feature, diagnose a bug, refactor across files, draft technical docs or root-cause writeups | Working-tree diff, docs, and focused regression results |
| Codex `gpt-6.3-astra` · xhigh (default-on pre-commit review) | Review pending changes in a read-only sandbox | Findings Gemini can check against source, callers, and tests |

## Installation

Use the Antigravity App, IDE, or CLI with a local `codex` executable on `PATH`. Sign in to Codex and confirm that your provider offers the worker presets, or customize them below. Choose one install scope.

**1. Install with the Antigravity CLI**

```sh
agy plugin install myhloli/agy-codex-commander
agy plugin list
```

If your CLI expects a full GitHub URL, run `agy plugin install https://github.com/myhloli/agy-codex-commander` and confirm `codex-commander` appears in the listing. The [Antigravity plugin guide](https://antigravity.google/docs/plugins) covers installation and management.

**2. Clone globally for this user**

macOS or Linux:

```sh
git clone https://github.com/myhloli/agy-codex-commander.git ~/.gemini/config/plugins/codex-commander
```

Windows PowerShell:

```powershell
git clone https://github.com/myhloli/agy-codex-commander.git "$env:USERPROFILE\.gemini\config\plugins\codex-commander"
```

**3. Share a workspace install with the team**

From the team's Git repository root, pin the plugin as a submodule. Include the submodule entry and `.gitmodules` in the team's usual review. Teammates can then initialize the pinned version.

```sh
git submodule add https://github.com/myhloli/agy-codex-commander.git .agents/plugins/codex-commander
```

```sh
git submodule update --init .agents/plugins/codex-commander
```

## Customization

To swap a model or change its reasoning effort, update both the routing rule and the skill's command templates—see the [model preset guide](./skills/codex-dispatch/references/model-presets.md).

To turn the plugin on or off in the Antigravity App, open **Customizations → Installed**, find **Codex Commander**, and toggle **Enable** or **Disable**.

## Example workflows

- **Stream a CSV export.** Gemini defines the empty-input and quoting contract, then asks Astra high to implement streaming. In the pre-commit review, Astra xhigh flags a missing header on empty input and a possible encoding change. Gemini reproduces the missing header and checks that the CLI still opens the file as UTF-8. Astra high fixes the header and adds a regression test. Gemini checks the diff and test, then runs the xhigh review again before committing.
- **Label scanned pages.** Give Gemini the images and a schema with filename and label fields. It sends batches to `gpt-6.2-sol` with one `-i` per image and `--output-schema` for the result, checks filenames for omissions and duplicates, and spot-checks ambiguous pages against the labels. See [copy-ready briefs and schema](./skills/codex-dispatch/references/brief-examples.md).

## Design highlights and FAQ

**What happens before a commit?** Commander runs a read-only Astra xhigh review of pending code changes by default. A finding can depend on an unreachable call path or describe optional cleanup, so Gemini checks each one against the code and tests. Astra high fixes confirmed must-fix issues. After substantive fixes, Commander repeats the review until all must-fix issues are resolved. To skip it for this commit, say “Skip the pre-commit review.”

**Why pass explicit flags?** `-m`, `-c model_reasoning_effort=...`, and `-s` pin the model, effort, and worker sandbox for each job. Native review also passes `-c review_model=gpt-6.3-astra` because a personal `review_model` setting takes precedence over `-m`.

**How does the workflow adapt to `gpt-6.3-astra`'s better communication?** `gpt-6.3-astra` writes clearer, more natural prose than 6.2, so Commander can delegate technical docs or root-cause writeups and reuse verified plain-language explanations instead of rewriting everything from scratch. Briefs still stay bounded and request concise, evidence-first reports without filler, and Commander still inspects the underlying diff and tests rather than taking a fluent summary on trust.

**Where is the session history?** The skill omits `--ephemeral` so Codex can retain its JSONL sessions under `~/.codex/sessions/` for auditing and usage trackers such as CC Switch. The separate `-o` file contains the worker's final message.

**What reduces approval prompts?** Each dispatch begins with `codex exec`. Jobs that need a brief read it from a literal path. An existing host prefix approval can match the simple command. Host policy still controls execution.

**How do I update?** Run `git pull --ff-only` inside a manual global clone. For a team submodule, review and advance the pinned revision in the parent project. For a CLI-staged copy, reinstall from the same source and check `agy plugin list`.

## License

Copyright © 2026 myhloli. [MIT License](./LICENSE)
