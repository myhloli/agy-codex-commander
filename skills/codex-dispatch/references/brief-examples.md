# Worked briefs

### Preserve the CSV export contract · gpt-6.2-astra · high

```markdown
## Goal
Stream CSV rows so exporting a large result does not retain every row in memory.
## Context & Relevant Files
Trace the public export command in src/cli.py to the writer in src/export.py.
Use tests/test_export.py and its fixtures for the current output contract.
## Concrete Requirements
Preserve header order, quoting, encoding, and empty-input behavior. Accept a single-pass iterator.
## Constraints
Limit edits to the writer, its caller if needed, and export tests. Preserve public signatures and dependencies.
## Verification Required
Run python -m unittest discover -s tests -p test_export.py. Compare old and new bytes on the fixture.
Exercise a single-pass source and verify that output starts before the source is exhausted.
## Final Report Format
List changed paths, the compatibility comparison, test result, and any unverified cases.
```

### Label document images · gpt-6.2-sol · high

```markdown
## Goal
Classify each attached page by its dominant visible content.
## Context & Relevant Files
Attachments in order: 001.png, 002.png. The output schema is labels.schema.json.
## Concrete Requirements
Return one row per filename, in order. Use table for a dominant cell grid, prose for continuous text,
and unclear for unreadable pages or mixed pages with no dominant type.
## Constraints
Use only visible evidence. Keep the original filenames. Leave all input files untouched.
## Verification Required
Check that each input appears exactly once and every label belongs to the allowed set.
## Final Report Format
Return only the JSON object accepted by the supplied schema.
```

Save this as `labels.schema.json` for the visual invocation's `--output-schema` argument.

```json
{
  "type": "object",
  "additionalProperties": false,
  "required": ["rows"],
  "properties": {
    "rows": {
      "type": "array",
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": ["filename", "label"],
        "properties": {
          "filename": {"type": "string"},
          "label": {"type": "string", "enum": ["table", "prose", "unclear"]}
        }
      }
    }
  }
}
```

### Inventory configuration readers · gpt-6.2-sol · high

```markdown
## Goal
Determine which public entry points honor the EXPORT_FORMAT environment setting.
## Context & Relevant Files
Start at the CLI and server entry points declared in pyproject.toml. Follow imports into src/.
## Concrete Requirements
Map each entry point to its reader, default, precedence relative to command-line flags, and tests.
## Constraints
Read only. Distinguish observed code paths from unresolved dynamic imports.
## Verification Required
Search with rg -n EXPORT_FORMAT . and reconcile matches against callers and tests.
Check one flag-plus-environment case by tracing the branch that wins.
## Final Report Format
Return one row per entry point with file:line evidence, precedence, and test coverage.
List unresolved calls separately so they can be inspected.
```
