# Changelog

This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.2.0] - 2026-12-07

### Added

- A default-on, read-only pre-commit review with `gpt-6.2-astra` at `xhigh` effort. Users can explicitly skip it for a commit.
- Commander verifies each finding against the code and dispatches confirmed must-fix defects to Astra high. Substantive fixes receive a follow-up review before commit.
- A worked remediation brief, review command templates, and matching English and Simplified Chinese workflow diagrams, examples, and FAQ entries.

## [1.1.0] - 2026-12-01

### Added

- English and Simplified Chinese installation guides, a shared plugin logo, and starter prompts.
- Separate presets for objective work and engineering, with examples for image labeling, refactoring, and repository surveys.
- Local and CI checks for the manifest, rule, skill references, artwork, and repository hygiene.

## [1.0.0] - 2026-11-28

### Added

- Initial Commander workflow for briefing local Codex workers and reviewing their results in Antigravity.
