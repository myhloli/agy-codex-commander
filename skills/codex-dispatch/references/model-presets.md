# Customize model presets

The shipped presets use high reasoning effort for both workers. Model access and supported efforts depend on the local Codex CLI and provider.

1. Open the model picker with `/model` in an interactive Codex session. Inspect the models and efforts available for the active account. If present, `~/.codex/models_cache.json` also lists model slugs and their supported reasoning levels. Check the picker if the cache appears stale.
2. Select an effort supported by that particular model. Depending on the model, choices can include `low`, `medium`, `high`, `xhigh`, `max`, or `ultra`. For example, use `medium` for a routine inventory or `xhigh` for a difficult debugging task.
3. Edit the routing table and dispatch rule in [rules/AGENTS.md](../../../rules/AGENTS.md). Then update the matching role, flags, and invocation templates in [skills/codex-dispatch/SKILL.md](../SKILL.md). Keep a conditional effort exception explicit in both files.
4. Verify a small dispatch with the new `-m` and `-c model_reasoning_effort=...` values and the usual explicit sandbox. For a published fork, align its starter prompts and README examples with the new defaults.
