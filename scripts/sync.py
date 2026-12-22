#!/usr/bin/env python3
"""Sync the bundled skills from their upstream repositories.

The script clones the six upstream repositories into a temporary directory,
rebuilds the plugin tree, validates every skill, and writes the result back to
the repository. It is idempotent: when nothing changed upstream, it exits
without touching the working tree.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import yaml  # type: ignore
except ImportError:
    yaml = None

REPO_ROOT = Path(__file__).resolve().parent.parent

SOURCES = [
    {
        "key": "pstack",
        "label": "pstack",
        "repo": "cursor/plugins",
        "path": "pstack/skills",
        "url": "https://github.com/cursor/plugins/tree/main/pstack/skills",
        "clone_url": "https://github.com/cursor/plugins.git",
        "sparse": ["pstack/skills"],
        "layout": "flat",
        "license": "MIT",
        "license_file": "pstack-MIT.txt",
        "license_source": "pstack/LICENSE",
        "copyright": "Copyright (c) 2026 Lauren Tan",
    },
    {
        "key": "mattpocock",
        "label": "mattpocock",
        "repo": "mattpocock/skills",
        "path": "skills",
        "url": "https://github.com/mattpocock/skills/tree/main/skills",
        "clone_url": "https://github.com/mattpocock/skills.git",
        "sparse": ["skills"],
        "layout": "nested",
        "license": "MIT",
        "license_file": "mattpocock-MIT.txt",
        "license_source": "LICENSE",
        "copyright": "Copyright (c) 2026 Matt Pocock",
    },
    {
        "key": "emil",
        "label": "emilkowalski",
        "repo": "emilkowalski/skills",
        "path": "skills",
        "url": "https://github.com/emilkowalski/skills/tree/main/skills",
        "clone_url": "https://github.com/emilkowalski/skills.git",
        "sparse": ["skills"],
        "layout": "flat",
        "license": "MIT",
        "license_file": "emilkowalski-MIT.txt",
        "license_source": "LICENSE",
        "copyright": "Copyright (c) 2026 Emil Kowalski",
    },
    {
        "key": "heydamir",
        "label": "heydamir",
        "repo": "heydamir/unslop",
        "path": "skills/unslop",
        "url": "https://github.com/heydamir/unslop/tree/main/skills/unslop",
        "clone_url": "https://github.com/heydamir/unslop.git",
        "sparse": ["skills/unslop"],
        "layout": "single",
        "license": "CC-BY-4.0",
        "license_file": "heydamir-CC-BY-4.0.txt",
        "license_source": "LICENSE",
        "copyright": "Copyright (c) Damir Sokolovsky (@heydamir)",
    },
    {
        "key": "impeccable",
        "label": "impeccable",
        "repo": "pbakaus/impeccable",
        "path": "cursor-plugin/skills/impeccable",
        "url": "https://github.com/pbakaus/impeccable/tree/main/cursor-plugin/skills/impeccable",
        "clone_url": "https://github.com/pbakaus/impeccable.git",
        "sparse": ["cursor-plugin/skills/impeccable"],
        "layout": "single",
        "license": "Apache-2.0",
        "license_file": "impeccable-Apache-2.0.txt",
        "license_source": "LICENSE",
        "copyright": "Copyright (c) Paul Bakaus",
    },
    {
        "key": "agent-browser",
        "label": "agent-browser",
        "repo": "vercel-labs/agent-browser",
        "path": "skills/agent-browser",
        "url": "https://github.com/vercel-labs/agent-browser/tree/main/skills/agent-browser",
        "clone_url": "https://github.com/vercel-labs/agent-browser.git",
        "sparse": ["skills/agent-browser"],
        "layout": "single",
        "license": "Apache-2.0",
        "license_file": "agent-browser-Apache-2.0.txt",
        "license_source": "LICENSE",
        "copyright": "Copyright (c) Vercel, Inc.",
    },
]

RENAMES = {
    "pstack": {"tdd": "tdd-backnotprop", "teach": "teach-backnotprop"},
    "emil": {"prototype": "prototype-emilkowalski"},
    "heydamir": {"unslop": "unslop-heydamir"},
}

MANAGED_PATHS = [
    "skills",
    "licenses",
    "plugin.json",
    "README.md",
    "THIRD_PARTY_NOTICES.md",
    "icon.svg",
]

ICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128">
  <rect width="128" height="128" rx="28" fill="#111827"/>
  <rect x="24" y="30" width="80" height="16" rx="8" fill="#F59E0B"/>
  <rect x="24" y="56" width="56" height="16" rx="8" fill="#10B981"/>
  <rect x="24" y="82" width="68" height="16" rx="8" fill="#6366F1"/>
</svg>
"""


def run(cmd: list[str], cwd: Path | None = None) -> None:
    subprocess.run(cmd, cwd=cwd, check=True)


def fetch_sources(dest: Path) -> None:
    for source in SOURCES:
        target = dest / source["key"]
        print(f"Cloning {source['repo']}...")
        run(
            [
                "git",
                "clone",
                "--depth",
                "1",
                "--filter=blob:none",
                "--no-checkout",
                source["clone_url"],
                str(target),
            ]
        )
        run(
            [
                "git",
                "-C",
                str(target),
                "sparse-checkout",
                "set",
                "--cone",
                *source["sparse"],
            ]
        )
        run(["git", "-C", str(target), "checkout"])
        license_path = target / source["license_source"]
        license_path.parent.mkdir(parents=True, exist_ok=True)
        license_data = subprocess.run(
            ["git", "-C", str(target), "show", f"HEAD:{source['license_source']}"],
            check=True,
            capture_output=True,
        ).stdout
        license_path.write_bytes(license_data)


def source_sha(source_dir: Path) -> str:
    try:
        out = subprocess.run(
            ["git", "-C", str(source_dir), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
        return out.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        sha_file = source_dir / ".sha"
        if sha_file.is_file():
            return sha_file.read_text(encoding="utf-8").strip()
        return "unknown"


def copy_skill(src: Path, dest: Path) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest, copy_function=shutil.copy2)


def replace_text(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    if old not in text:
        raise SystemExit(f"missing expected text in {path}: {old!r}")
    path.write_text(text.replace(old, new), encoding="utf-8")


def regex_replace(path: Path, pattern: str, repl: str) -> None:
    text = path.read_text(encoding="utf-8")
    new_text, count = re.subn(pattern, repl, text)
    if count == 0:
        raise SystemExit(f"pattern not found in {path}: {pattern}")
    path.write_text(new_text, encoding="utf-8")


def set_frontmatter_name(path: Path, new_name: str) -> None:
    text = path.read_text(encoding="utf-8")
    new_text, count = re.subn(
        r"(?m)^name:\s*.*$", f"name: {new_name}", text, count=1
    )
    if count != 1:
        raise SystemExit(f"could not set name in {path}")
    path.write_text(new_text, encoding="utf-8")


def parse_frontmatter(text: str) -> dict[str, str] | None:
    match = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    if not match:
        return None
    if yaml is not None:
        try:
            data = yaml.safe_load(match.group(1))
            if isinstance(data, dict):
                return {
                    str(key): "" if value is None else str(value)
                    for key, value in data.items()
                }
        except Exception:
            pass
    lines = match.group(1).splitlines()
    fields: dict[str, str] = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if ":" not in line:
            i += 1
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if value in (">", "|", ">-", "|-", ">+", "|+"):
            block: list[str] = []
            i += 1
            while i < len(lines) and (
                lines[i].startswith((" ", "\t")) or not lines[i].strip()
            ):
                block.append(lines[i].strip())
                i += 1
            joiner = " " if value.startswith(">") else "\n"
            fields[key] = joiner.join(block).strip()
            continue
        if value.startswith('"'):
            raw = value
            while not (
                len(raw) >= 2
                and raw.endswith('"')
                and not raw.endswith('\\"')
            ):
                i += 1
                if i >= len(lines):
                    break
                raw += "\n" + lines[i].strip()
            try:
                fields[key] = json.loads(raw)
            except json.JSONDecodeError:
                fields[key] = raw.strip('"')
        elif value.startswith("'"):
            raw = value
            while not (len(raw) >= 2 and raw.endswith("'")):
                i += 1
                if i >= len(lines):
                    break
                raw += "\n" + lines[i].strip()
            fields[key] = raw[1:-1].replace("''", "'")
        else:
            fields[key] = value
        i += 1
    return fields


def validate_skills(skills_dir: Path) -> None:
    errors: list[str] = []
    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir())
    if not skill_dirs:
        errors.append("no skills found")
    names = [p.name for p in skill_dirs]
    if len(set(names)) != len(names):
        errors.append("duplicate skill folder names")
    for skill_dir in skill_dirs:
        name = skill_dir.name
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", name):
            errors.append(f"invalid skill folder name: {name}")
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"missing SKILL.md: {name}")
            continue
        fields = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        if fields is None:
            errors.append(f"missing frontmatter: {name}")
            continue
        if "name" in fields and fields["name"] != name:
            errors.append(
                f"frontmatter name mismatch in {name}: {fields['name']!r}"
            )
        description = fields.get("description", "")
        if not description.strip():
            errors.append(f"missing description: {name}")
        elif len(description) > 1024:
            errors.append(
                f"description too long in {name}: {len(description)} characters"
            )
    files = [p for p in skills_dir.rglob("*") if p.is_file()]
    total_bytes = sum(p.stat().st_size for p in files)
    if len(files) > 2000:
        errors.append(f"too many files: {len(files)} (limit 2000)")
    if total_bytes > 20 * 1024 * 1024:
        errors.append(
            f"plugin too large: {total_bytes} bytes (limit 20 MiB)"
        )
    if errors:
        for error in errors:
            print(f"validation error: {error}", file=sys.stderr)
        raise SystemExit(1)


def skill_dirs_for(source: dict, source_dir: Path) -> list[Path]:
    root = source_dir / source["path"]
    layout = source["layout"]
    if layout == "flat":
        return sorted(p for p in root.iterdir() if p.is_dir())
    if layout == "nested":
        return sorted(p.parent for p in root.glob("*/*/SKILL.md"))
    if layout == "single":
        return [root]
    raise SystemExit(f"unknown layout for {source['key']}: {layout}")


def build_tree(sources_dir: Path, build_dir: Path, version: str) -> dict:
    skills_dir = build_dir / "skills"
    licenses_dir = build_dir / "licenses"
    skills_dir.mkdir(parents=True)
    licenses_dir.mkdir(parents=True)

    source_of: dict[str, str] = {}
    shas: dict[str, str] = {}

    for source in SOURCES:
        source_dir = sources_dir / source["key"]
        shas[source["key"]] = source_sha(source_dir)
        for original_dir in skill_dirs_for(source, source_dir):
            original_name = original_dir.name
            new_name = RENAMES.get(source["key"], {}).get(
                original_name, original_name
            )
            if new_name in source_of:
                raise SystemExit(f"duplicate skill name: {new_name}")
            copy_skill(original_dir, skills_dir / new_name)
            source_of[new_name] = source["key"]

        license_src = source_dir / source["license_source"]
        if not license_src.is_file():
            raise SystemExit(f"missing license file: {license_src}")
        shutil.copy2(license_src, licenses_dir / source["license_file"])

    # Renamed frontmatter names
    for source_key, mapping in RENAMES.items():
        for new_name in mapping.values():
            set_frontmatter_name(
                skills_dir / new_name / "SKILL.md", new_name
            )

    # pstack cross-references to renamed skills
    poteto_help = skills_dir / "poteto-help/SKILL.md"
    replace_text(poteto_help, "../tdd/SKILL.md", "../tdd-backnotprop/SKILL.md")
    replace_text(
        poteto_help, "../teach/SKILL.md", "../teach-backnotprop/SKILL.md"
    )
    regex_replace(poteto_help, r"(?<![\w-])/tdd(?![\w-])", "/tdd-backnotprop")
    regex_replace(
        poteto_help, r"(?<![\w-])/teach(?![\w-])", "/teach-backnotprop"
    )
    replace_text(
        poteto_help,
        "../../README.md",
        "https://github.com/cursor/plugins/blob/main/pstack/README.md",
    )
    replace_text(
        poteto_help,
        "../../docs/",
        "https://github.com/cursor/plugins/blob/main/pstack/docs/",
    )

    recipes = skills_dir / "poteto-help/references/recipes.md"
    regex_replace(recipes, r"(?<![\w-])/tdd(?![\w-])", "/tdd-backnotprop")
    regex_replace(recipes, r"(?<![\w-])/teach(?![\w-])", "/teach-backnotprop")

    prompting = skills_dir / "poteto-help/references/prompting.md"
    regex_replace(
        prompting, r"(?<![\w-])/teach(?![\w-])", "/teach-backnotprop"
    )

    bug_fix = skills_dir / "poteto-mode/playbooks/bug-fix.md"
    replace_text(bug_fix, "**tdd** skill", "**tdd-backnotprop** skill")

    # emil cross-references to renamed prototype skill
    ask_emil = skills_dir / "ask-emil/SKILL.md"
    regex_replace(
        ask_emil, r"(?<![\w-])/prototype(?![\w-])", "/prototype-emilkowalski"
    )

    ui_research = skills_dir / "ui-research/SKILL.md"
    regex_replace(
        ui_research,
        r"(?<![\w-])/prototype(?![\w-])",
        "/prototype-emilkowalski",
    )
    replace_text(
        ui_research,
        "For building several versions to compare use prototype;",
        "For building several versions to compare use prototype-emilkowalski;",
    )

    break_ui = skills_dir / "break-ui/SKILL.md"
    replace_text(
        break_ui, "(that's `prototype`)", "(that's `prototype-emilkowalski`)"
    )

    # heydamir self-reference
    openai_yaml = skills_dir / "unslop-heydamir/agents/openai.yaml"
    replace_text(openai_yaml, "$unslop", "$unslop-heydamir")

    # agent-browser: make the skill visible in Capy
    agent_browser = skills_dir / "agent-browser/SKILL.md"
    text = agent_browser.read_text(encoding="utf-8")
    agent_browser.write_text(
        text.replace("hidden: true\n", ""), encoding="utf-8"
    )

    # Keep line endings consistent with the upstream .gitattributes rules.
    for cmd_file in skills_dir.rglob("*.cmd"):
        data = (
            cmd_file.read_bytes()
            .replace(b"\r\n", b"\n")
            .replace(b"\n", b"\r\n")
        )
        cmd_file.write_bytes(data)
    for sh_file in skills_dir.rglob("*.sh"):
        data = sh_file.read_bytes().replace(b"\r\n", b"\n")
        sh_file.write_bytes(data)

    # The impeccable launcher is invoked directly by the skill.
    impeccable_launcher = skills_dir / "impeccable/scripts/impeccable"
    if impeccable_launcher.is_file():
        data = impeccable_launcher.read_bytes().replace(b"\r\n", b"\n")
        impeccable_launcher.write_bytes(data)
        impeccable_launcher.chmod(impeccable_launcher.stat().st_mode | 0o111)

    validate_skills(skills_dir)

    total = len(source_of)
    counts: dict[str, int] = {}
    for key in source_of.values():
        counts[key] = counts.get(key, 0) + 1

    plugin = {
        "$schema": "https://agent-plugins.org/schemas/1.1.0/plugin.schema.json",
        "name": "capy-skills",
        "version": version,
        "displayName": "Capy Skills",
        "description": (
            f"A curated bundle of {total} agent skills for engineering, "
            "design, animation, writing, and browser automation, packaged "
            "as a Capy plugin."
        ),
        "author": {"name": "Dylan Li", "url": "https://github.com/DylanLIiii"},
        "homepage": "https://github.com/DylanLIiii/capy-skills",
        "repository": "https://github.com/DylanLIiii/capy-skills",
        "license": "MIT AND CC-BY-4.0 AND Apache-2.0",
        "keywords": [
            "skills",
            "capy",
            "engineering",
            "design",
            "animation",
            "tdd",
            "code-review",
            "browser-automation",
        ],
        "extensions": {
            "ai.capy": {
                "displayName": "Capy Skills",
                "icon": "icon.svg",
            }
        },
    }
    (build_dir / "plugin.json").write_text(
        json.dumps(plugin, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (build_dir / "icon.svg").write_text(ICON_SVG, encoding="utf-8")

    descriptions: dict[str, str] = {}
    for skill_dir in sorted(skills_dir.iterdir()):
        if not skill_dir.is_dir():
            continue
        fields = parse_frontmatter(
            (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        )
        descriptions[skill_dir.name] = (
            fields.get("description", "") if fields else ""
        )

    def clean_desc(desc: str) -> str:
        desc = re.sub(r"\s+", " ", desc).strip().replace("|", "\\|")
        if len(desc) > 140:
            desc = desc[:137].rstrip() + "..."
        return desc

    lines: list[str] = []
    lines.append("# Capy Skills")
    lines.append("")
    lines.append(
        f"A Capy plugin that bundles **{total} agent skills** from six public "
        "skill repositories: pstack, Matt Pocock, Emil Kowalski, "
        "heydamir/unslop, pbakaus/impeccable, and vercel-labs/agent-browser."
    )
    lines.append("")
    lines.append("## Install in Capy")
    lines.append("")
    lines.append(
        "Open **Settings → MCP & plugins → Add your own → GitHub repository** "
        "and paste:"
    )
    lines.append("")
    lines.append("```text")
    lines.append("https://github.com/DylanLIiii/capy-skills")
    lines.append("```")
    lines.append("")
    lines.append("Or use the direct install link:")
    lines.append("")
    lines.append("```text")
    lines.append(
        "https://capy.ai/settings/mcp?github=https://github.com/DylanLIiii/capy-skills"
    )
    lines.append("```")
    lines.append("")
    lines.append(
        "The plugin is a standard Agent Plugins 1.1.0 package: `plugin.json` "
        "at the root and one folder per skill under `skills/<name>/SKILL.md`. "
        "Capy reads the skills on cloud machines where the plugin is "
        "available. Click **Sync** on the plugin page to pull updates after "
        "this repository changes."
    )
    lines.append("")
    lines.append("## Syncing")
    lines.append("")
    lines.append(
        "The [Sync upstream skills](.github/workflows/sync-upstream.yml) "
        "workflow runs daily at 03:00 UTC and can be triggered manually from "
        "the Actions tab. It clones the six upstream repositories, rebuilds "
        "`skills/`, `licenses/`, `plugin.json`, `README.md`, and "
        "`THIRD_PARTY_NOTICES.md`, validates every skill, bumps the plugin "
        "patch version when something changed, and commits the result to "
        "`main`."
    )
    lines.append("")
    lines.append("To run the same sync locally:")
    lines.append("")
    lines.append("```bash")
    lines.append("python3 scripts/sync.py")
    lines.append("```")
    lines.append("")
    lines.append(
        "Pass `--check` to see whether an update is available without writing "
        "files."
    )
    lines.append("")
    lines.append("## Sources")
    lines.append("")
    lines.append("| Source | Path | Skills | License |")
    lines.append("| --- | --- | ---: | --- |")
    for source in SOURCES:
        lines.append(
            f"| [{source['repo']}]({source['url']}) | `{source['path']}` | "
            f"{counts.get(source['key'], 0)} | {source['license']} |"
        )
    lines.append("")
    lines.append(
        "Counts reflect the current upstream contents at the last sync. The "
        "repository is refreshed automatically by the sync workflow."
    )
    lines.append("")
    lines.append("## Naming collisions")
    lines.append("")
    lines.append(
        "Four skill names exist in more than one source. Following the Magpie "
        "naming convention, the Matt Pocock versions keep the bare names and "
        "the others are suffixed with their author:"
    )
    lines.append("")
    lines.append("| Original name | Included as | Source |")
    lines.append("| --- | --- | --- |")
    lines.append("| `tdd` | `tdd` | mattpocock/skills |")
    lines.append(
        "| `tdd` | `tdd-backnotprop` | cursor/plugins · pstack/skills |"
    )
    lines.append("| `teach` | `teach` | mattpocock/skills |")
    lines.append(
        "| `teach` | `teach-backnotprop` | cursor/plugins · pstack/skills |"
    )
    lines.append("| `prototype` | `prototype` | mattpocock/skills |")
    lines.append(
        "| `prototype` | `prototype-emilkowalski` | emilkowalski/skills |"
    )
    lines.append("| `unslop` | `unslop` | cursor/plugins · pstack/skills |")
    lines.append("| `unslop` | `unslop-heydamir` | heydamir/unslop |")
    lines.append("")
    lines.append(
        "Cross-references inside the affected skills are updated to the "
        "renamed folders. The `agent-browser` skill's `hidden: true` flag is "
        "removed so Capy lists it."
    )
    lines.append("")
    lines.append("## Skills")
    lines.append("")
    for source in SOURCES:
        key = source["key"]
        names = sorted(n for n, k in source_of.items() if k == key)
        lines.append(f"### {source['label']} ({len(names)})")
        lines.append("")
        lines.append(
            f"Source: [{source['repo']} · `{source['path']}`]({source['url']})"
        )
        lines.append("")
        lines.append("| Skill | Description |")
        lines.append("| --- | --- |")
        for name in names:
            lines.append(
                f"| `{name}` | {clean_desc(descriptions.get(name, ''))} |"
            )
        lines.append("")
    lines.append("## Attribution and licenses")
    lines.append("")
    lines.append(
        "Each skill remains the work of its original author and is included "
        "under its upstream license. Full license texts are in "
        "[`licenses/`](licenses/), and per-source provenance is in "
        "[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)."
    )
    lines.append("")
    lines.append(
        "This repository only packages the skills; it does not modify their "
        "behavior beyond the collision renames, cross-reference updates, and "
        "the `agent-browser` visibility flag noted above."
    )
    lines.append("")
    (build_dir / "README.md").write_text("\n".join(lines), encoding="utf-8")

    notices: list[str] = []
    notices.append("# Third-Party Notices")
    notices.append("")
    notices.append(
        "This repository bundles skills from the following upstream projects. "
        "Each skill is distributed under the license of its source repository."
    )
    notices.append("")
    for source in SOURCES:
        notices.append(f"## {source['repo']}")
        notices.append("")
        notices.append(f"- Source path: `{source['path']}`")
        notices.append(f"- Source URL: {source['url']}")
        notices.append(f"- Commit: `{shas[source['key']]}`")
        notices.append(f"- License: {source['license']}")
        notices.append(f"- Copyright: {source['copyright']}")
        notices.append(
            f"- License text: [`licenses/{source['license_file']}`]"
            f"(licenses/{source['license_file']})"
        )
        notices.append("")
    notices.append("## Notes")
    notices.append("")
    notices.append(
        "- `tdd`, `teach`, and `prototype` from pstack/emilkowalski were "
        "renamed to `tdd-backnotprop`, `teach-backnotprop`, and "
        "`prototype-emilkowalski` to avoid collisions with the Matt Pocock "
        "skills."
    )
    notices.append(
        "- `unslop` from heydamir/unslop was renamed to `unslop-heydamir` to "
        "avoid colliding with pstack's `unslop`."
    )
    notices.append(
        "- The `agent-browser` skill's `hidden: true` frontmatter flag was "
        "removed so Capy lists it."
    )
    notices.append(
        "- Internal cross-references in the affected skills were updated to "
        "the renamed folders, and pstack's `poteto-help` documentation links "
        "were pointed at the upstream GitHub URLs."
    )
    notices.append("")
    (build_dir / "THIRD_PARTY_NOTICES.md").write_text(
        "\n".join(notices), encoding="utf-8"
    )

    return {
        "total": total,
        "counts": counts,
        "source_of": source_of,
        "shas": shas,
    }


def snapshot(root: Path, paths: list[str]) -> dict[str, tuple[int, bytes]]:
    result: dict[str, tuple[int, bytes]] = {}
    for rel in paths:
        target = root / rel
        if target.is_file():
            result[rel] = (
                stat.S_IMODE(target.stat().st_mode),
                target.read_bytes(),
            )
        elif target.is_dir():
            for path in sorted(target.rglob("*")):
                if path.is_file():
                    result[str(path.relative_to(root))] = (
                        stat.S_IMODE(path.stat().st_mode),
                        path.read_bytes(),
                    )
    return result


def diff_snapshots(
    old: dict[str, tuple[int, bytes]],
    new: dict[str, tuple[int, bytes]],
) -> tuple[list[str], list[str], list[str]]:
    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    changed = sorted(k for k in set(old) & set(new) if old[k] != new[k])
    return added, removed, changed


def bump_patch(version: str) -> str:
    parts = version.split(".")
    if len(parts) == 3 and all(part.isdigit() for part in parts):
        return f"{parts[0]}.{parts[1]}.{int(parts[2]) + 1}"
    return version


def current_version(repo_root: Path) -> str:
    plugin_path = repo_root / "plugin.json"
    if not plugin_path.is_file():
        return "1.0.0"
    try:
        return json.loads(plugin_path.read_text(encoding="utf-8")).get(
            "version", "1.0.0"
        )
    except json.JSONDecodeError:
        return "1.0.0"


def write_tree(build_dir: Path, repo_root: Path) -> None:
    for rel in ["skills", "licenses"]:
        target = repo_root / rel
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(build_dir / rel, target, copy_function=shutil.copy2)
    for rel in ["plugin.json", "README.md", "THIRD_PARTY_NOTICES.md", "icon.svg"]:
        shutil.copy2(build_dir / rel, repo_root / rel)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sources",
        type=Path,
        help="Directory containing already-cloned upstream repositories, "
        "keyed by pstack, mattpocock, emil, heydamir, impeccable, and "
        "agent-browser. When omitted, the repositories are cloned into a "
        "temporary directory.",
    )
    parser.add_argument(
        "--repo",
        type=Path,
        default=REPO_ROOT,
        help="Repository root to update (default: the parent of scripts/).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Report whether an update is available without writing files.",
    )
    args = parser.parse_args()

    repo_root = args.repo.resolve()
    temp_dir: tempfile.TemporaryDirectory[str] | None = None
    try:
        if args.sources:
            sources_dir = args.sources.resolve()
        else:
            temp_dir = tempfile.TemporaryDirectory(prefix="capy-skills-sync-")
            sources_dir = Path(temp_dir.name) / "sources"
            sources_dir.mkdir()
            fetch_sources(sources_dir)

        version = current_version(repo_root)
        with tempfile.TemporaryDirectory(prefix="capy-skills-build-") as build_tmp:
            build_dir = Path(build_tmp)
            info = build_tree(sources_dir, build_dir, version)

            old = snapshot(repo_root, MANAGED_PATHS)
            new = snapshot(build_dir, MANAGED_PATHS)
            added, removed, changed = diff_snapshots(old, new)

            if not added and not removed and not changed:
                print(
                    f"No upstream changes ({info['total']} skills, "
                    f"version {version})."
                )
                return 0

            print(
                f"Upstream changes: {len(added)} added, {len(removed)} removed, "
                f"{len(changed)} changed."
            )
            for label, items in [
                ("added", added),
                ("removed", removed),
                ("changed", changed),
            ]:
                for item in items[:20]:
                    print(f"  {label}: {item}")
                if len(items) > 20:
                    print(f"  ... and {len(items) - 20} more {label}")

            if args.check:
                return 1

            new_version = bump_patch(version)
            if new_version != version:
                plugin = json.loads(
                    (build_dir / "plugin.json").read_text(encoding="utf-8")
                )
                plugin["version"] = new_version
                (build_dir / "plugin.json").write_text(
                    json.dumps(plugin, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8",
                )

            write_tree(build_dir, repo_root)
            print(
                f"Synced {info['total']} skills; version "
                f"{version} -> {new_version}."
            )
            return 0
    finally:
        if temp_dir is not None:
            temp_dir.cleanup()


if __name__ == "__main__":
    sys.exit(main())
