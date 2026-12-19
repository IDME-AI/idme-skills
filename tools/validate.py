"""Validate library metadata, local links and discoverability."""
from pathlib import Path
import re

import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
CATEGORIES = {"research": "科研", "teaching": "教学", "field": "现场"}


def read(path):
    return path.read_text(encoding="utf-8")


def require(condition, path, problem):
    if not condition:
        raise ValueError(f"{path.relative_to(ROOT)}: {problem}")


def validate_skill(folder, index):
    name = folder.name
    category = folder.parent.name
    require(name.startswith(category + "-") and len(name) < 64
            and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)+", name), folder, "invalid name")
    entry = folder / "SKILL.md"
    text = read(entry)
    match = re.match(r"\A---\n(.*?)\n---\n(.*)", text, re.S)
    require(match, entry, "missing YAML frontmatter")
    meta = yaml.safe_load(match[1])
    require(meta["name"] == name, entry, "folder and name differ")
    require(isinstance(meta["description"], str) and meta["description"].strip(),
            entry, "missing description")
    agent = folder / "agents/openai.yaml"
    ui = yaml.safe_load(read(agent))["interface"]
    title = ui["display_name"]
    require(title.strip() and f"# {title}" in match[2].splitlines(), entry, "title mismatch")
    require(ui["short_description"].strip(), agent, "missing summary")
    require(re.findall(r"\$([a-z0-9-]+)", ui["default_prompt"]) == [name],
            agent, "wrong invocation")
    link = f"[{title}]({entry.relative_to(ROOT).as_posix()})"
    require(any(link in line and f"`{name}`" in line
                for line in index.splitlines()), entry, "update README table")


def check_links(path):
    for target in re.findall(r"\]\(([^)\s]+)\)", read(path)):
        if target.startswith(("https://", "http://", "mailto:", "#")):
            continue
        dest = (path.parent / target.split("#")[0]).resolve()
        base = ROOT
        if path.is_relative_to(SKILLS):
            # Category overviews link to the skills next to them.
            base = SKILLS.joinpath(*path.parent.relative_to(SKILLS).parts[:2])
        require(dest.is_relative_to(base) and dest.exists(), path, f"bad link {target}")


def main():
    index = read(ROOT / "README.md")
    actual = {p.name for p in SKILLS.iterdir() if p.is_dir()}
    require(actual == CATEGORIES.keys(), SKILLS, f"unexpected categories: {actual}")
    entries = set()
    for category, label in CATEGORIES.items():
        folders = [d for d in (SKILLS / category).iterdir() if d.is_dir()]
        require(f"[{label} · {len(folders)}](#{label}技能)" in index,
                ROOT / "README.md", f"update count for {category}")
        for folder in folders:
            validate_skill(folder, index)
            entries.add(folder / "SKILL.md")
        print(f"{category}: {len(folders)}")
    require(entries == set(SKILLS.rglob("SKILL.md")), SKILLS, "misplaced SKILL.md")
    for path in [ROOT / "README.md", ROOT / ".github/CONTRIBUTING.md", *SKILLS.rglob("*.md")]:
        check_links(path)
    print(f"Validated {len(entries)} skills and local Markdown links.")


if __name__ == "__main__":
    main()
