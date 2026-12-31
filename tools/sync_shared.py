#!/usr/bin/env python3
"""Copy shared files into plugin/. Edit them in shared/ and at the root, never in plugin/.

    python3 tools/sync_shared.py          write the copies
    python3 tools/sync_shared.py --check  exit 1 if any copy differs
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALL = ("place-briefing", "trip-planner", "field-companion")

# shared path -> (folder inside the skill, skills that use it)
TARGETS = {
    "five-lenses.md": ("references", ("place-briefing",)),
    "writing-a-brief.md": ("references", ("place-briefing",)),
    "trip-repository.md": ("references", ALL),
    "notion-setup.md": ("references", ALL),
    "tools-and-fallbacks.md": ("references", ALL),
    "asking-questions.md": ("references", ("place-briefing", "trip-planner")),
    "images.md": ("references", ("place-briefing", "trip-planner")),
    "maps.md": ("references", ("trip-planner",)),
    "costs.md": ("references", ("trip-planner", "field-companion")),
    "region-map.md": ("references", ("place-briefing", "trip-planner")),
    "draw_map.py": ("scripts", ("place-briefing", "trip-planner")),
    "trip-template": ("assets", ALL),
    "field-sheet.html": ("assets", ("field-companion",)),
}


# copied from the root, because directories read only plugin/
ROOT_FILES = ("README.md", "LICENSE")


def expected(root):
    """Return {destination: source} for every copy that should exist."""
    copies = {root / "plugin" / name: root / name for name in ROOT_FILES}
    for name, (folder, skills) in TARGETS.items():
        source = root / "shared" / name
        if not source.exists():
            raise FileNotFoundError(f"missing shared/{name}")
        files = sorted(p for p in source.rglob("*") if p.is_file()) if source.is_dir() else [source]
        for skill in skills:
            for path in files:
                copies[root / "plugin" / "skills" / skill / folder / path.relative_to(root / "shared")] = path
    return copies


def stale(root, copies):
    """Files left in a synced folder that no longer have a source."""
    managed = {
        root / "plugin" / "skills" / skill / folder
        for folder, skills in TARGETS.values()
        for skill in skills
        if folder != "scripts"  # a skill's own scripts live there too
    }
    return sorted(
        p for d in managed if d.exists() for p in d.rglob("*")
        if p.is_file() and p not in copies
    )


def sync(root=ROOT, check=False):
    copies = expected(root)
    problems = []
    for dest, source in copies.items():
        data = source.read_bytes()
        if dest.is_file() and dest.read_bytes() == data:
            continue
        problems.append(f"differs: {dest.relative_to(root)}")
        if not check:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
    for path in stale(root, copies):
        problems.append(f"no source: {path.relative_to(root)}")
        if not check:
            path.unlink()
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    problems = sync(check=args.check)
    for line in problems:
        print(line)
    if args.check and problems:
        print("Run: python3 tools/sync_shared.py", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
