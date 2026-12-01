"""Validate the plugin's release files with the Python standard library."""

import json
import math
import os
from pathlib import Path
import re
import shlex
import sys
from urllib.parse import unquote
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = Path(".github/scripts/validate_plugin.py")
SKILL_DIR = Path("skills/codex-dispatch")
REQUIRED_KEYS = {"name", "displayName", "description", "version"}
ALLOWED_KEYS = REQUIRED_KEYS | {
    "author", "homepage", "repository", "logo", "suggestedPrompts", "disabled",
}
PRIVATE_PATH_MARKERS = (b"/Users/", b"/Volumes/", b"/opt/homebrew/")
SECRET_PATTERNS = (
    re.compile(rb"(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{16,}"),
    re.compile(rb"(?<![A-Za-z0-9])gh[opsu]_[A-Za-z0-9]{20,}"),
)


def check_manifest(root):
    """Validate manifest keys, logo path, and starter prompts."""
    manifest = json.loads((root / "plugin.json").read_text(encoding="utf-8"))
    if not isinstance(manifest, dict):
        raise ValueError("plugin.json must contain an object")
    unknown = manifest.keys() - ALLOWED_KEYS
    if unknown:
        raise ValueError(f"unknown manifest keys: {', '.join(sorted(unknown))}")
    for key in sorted(REQUIRED_KEYS):
        value = manifest.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"missing or empty manifest field: {key}")

    logo = manifest.get("logo")
    if not isinstance(logo, str) or not logo.strip() or Path(logo).is_absolute():
        raise ValueError("logo must be a repository-relative file path")
    logo_path = (root / logo).resolve()
    if root not in logo_path.parents or not logo_path.is_file():
        raise ValueError("logo must point to a file inside the repository")
    prompts = manifest.get("suggestedPrompts")
    if not isinstance(prompts, list) or not 1 <= len(prompts) <= 3:
        raise ValueError("suggestedPrompts must contain 1 to 3 entries")
    if any(not isinstance(prompt, str) or not prompt.strip() for prompt in prompts):
        raise ValueError("each suggested prompt must be a non-empty string")


def check_rule(root):
    """Validate always-on rule formatting and byte budget."""
    data = (root / "rules/AGENTS.md").read_bytes()
    rule = data.decode("utf-8-sig").lstrip()
    if not rule or rule.startswith("---") or len(data) > 24000:
        raise ValueError("rules/AGENTS.md must be non-empty Markdown without frontmatter, <= 24000 bytes")


def check_skill(root):
    """Validate skill frontmatter fields and local reference links."""
    directory = root / SKILL_DIR
    skill = (directory / "SKILL.md").read_text(encoding="utf-8")
    front = re.match(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", skill, re.DOTALL)
    if not front:
        raise ValueError("SKILL.md must start with a closed frontmatter block")
    for key in ("name", "description"):
        if not re.search(rf"^{key}:[ \t]+\S", front[1], re.MULTILINE):
            raise ValueError(f"missing skill frontmatter field: {key}")

    links = re.findall(r"\]\(\s*<?(\./references/[^)\s>]+)", skill[front.end():])
    required = {"./references/brief-examples.md", "./references/model-presets.md"}
    targets = {unquote(link.split("#", 1)[0]) for link in links}
    if required - targets:
        raise ValueError(f"missing skill links: {', '.join(sorted(required - targets))}")
    for target in sorted(targets):
        if not (directory / target).is_file():
            raise ValueError(f"broken skill reference: {target}")


def check_svg(root):
    """Parse SVG artwork and require a finite positive square viewBox."""
    svg = ET.parse(root / "assets/logo.svg").getroot()
    if svg.tag not in ("svg", "{http://www.w3.org/2000/svg}svg"):
        raise ValueError("logo root must be svg")
    values = re.split(r"[\s,]+", svg.get("viewBox", "").strip())
    if len(values) != 4:
        raise ValueError("SVG viewBox requires four coordinates")
    box = tuple(map(float, values))
    if not all(map(math.isfinite, box)) or box[2] <= 0 or box[2] != box[3]:
        raise ValueError("SVG viewBox must be finite, positive, and square")


def check_documents(root):
    """Ensure required release documents exist."""
    for name in ("LICENSE", "README.md", "README_zh-CN.md", "CHANGELOG.md"):
        if not (root / name).is_file():
            raise ValueError(f"missing file: {name}")


def check_command_lines(data, path):
    """Join shell line continuations and reject --ephemeral on codex exec commands."""
    if b"--ephemeral" not in data:
        return
    content = re.sub(rb"[\\\x60^]\r?\n", b" ", data)
    for line in content.decode("utf-8", errors="replace").splitlines():
        command = re.match(r"^\s*(?:\$\s+)?(codex\s+exec\b.*)", line)
        if command and "--ephemeral" in command[1]:
            args = shlex.split(command[1], comments=True)
            if "--ephemeral" in args:
                raise ValueError(f"{path}: command disables session logging")


def check_hygiene(root):
    """Scan repository files for personal paths, secret tokens, and invalid flags."""
    for directory, subdirs, names in os.walk(root):
        subdirs[:] = sorted(name for name in subdirs if name != ".git")
        for name in sorted(names):
            path = Path(directory, name)
            relative = path.relative_to(root)
            if relative == SCRIPT or name == ".git":
                continue
            if path.is_symlink() and root not in path.resolve().parents:
                raise ValueError(f"{relative}: cannot scan link outside repository")
            data = path.read_bytes()
            if any(marker in data for marker in PRIVATE_PATH_MARKERS) or any(
                pattern.search(data) for pattern in SECRET_PATTERNS
            ):
                raise ValueError(f"{relative}: personal path or secret token")
            check_command_lines(data, relative)


def main():
    """Run all validation checks and return a non-zero exit code on failure."""
    checks = (
        ("Plugin manifest", check_manifest),
        ("Commander rule", check_rule),
        ("Dispatch skill and references", check_skill),
        ("SVG logo", check_svg),
        ("Release documents", check_documents),
        ("Repository hygiene", check_hygiene),
    )
    failures = 0
    for label, check in checks:
        try:
            check(ROOT)
        except (OSError, ValueError, ET.ParseError) as error:
            print(f"[FAIL] {label}: {error}")
            failures += 1
        else:
            print(f"[PASS] {label}")
    print(f"{len(checks) - failures}/{len(checks)} checks passed.")
    return int(failures > 0)


if __name__ == "__main__":
    sys.exit(main())
