#!/usr/bin/env python3
"""Build dist/whereabouts-<version>.zip for directories that take an upload.

    python3 tools/build_zip.py

Only the manifests, icon, README, license, and skills go in. The root plugin.json is
made here: OpenAI reads the listing text from it.
"""
import json
import re
import sys
import zipfile
from pathlib import Path

import sync_shared

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ".claude-plugin/plugin.json"
ICON = "assets/icon.png"
IGNORED = {"__pycache__", ".DS_Store"}
MAX_FILE = 256 * 1024
REPOSITORY = "https://github.com/Happy-Place-Labs/whereabouts"
LISTING = {
    "shortDescription": "Know a place, then travel it",
    "longDescription": (
        "Whereabouts is for travelers who want to understand a place, not only see its sights. "
        "It starts with a sourced brief on the land, water, ecology, peoples, and history, and on how to be a good guest. "
        "Then it helps you choose where to stay and shape your days, as open or as planned as you like. "
        "It can also make a Google Maps file, a page to print for each stop, and a journal. "
        "It does not book or pay for anything. Check hours, prices, and safety advice before you rely on them."),
    "category": "Travel",
    "capabilities": ["Research a place", "Plan an itinerary", "Export a map", "Make printable field sheets"],
    "supportURL": f"{REPOSITORY}/issues",
    "defaultPrompt": [
        "Use Whereabouts to help me get to know Oaxaca before my trip in March.",
        "Use Whereabouts to plan a week in Bali.",
        "Use Whereabouts for ideas today. We're in Ubud, tired, and it's raining.",
    ],
    "brandColor": "#55794A",
    "composerIcon": f"./{ICON}",
    "logo": f"./{ICON}",
}


def contents(root):
    files = [root / MANIFEST, root / "README.md", root / "LICENSE"]
    if (root / ICON).exists():
        files.append(root / ICON)
    files += sorted(p for p in (root / "skills").rglob("*")
                    if p.is_file() and not IGNORED & set(p.parts) and p.suffix != ".pyc")
    return files


def openai_manifest(root):
    """The portable manifest, with the listing details OpenAI asks for."""
    base = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    interface = {"displayName": base["displayName"], "developerName": base["author"]["name"],
                 "websiteURL": base["homepage"], **LISTING}
    fields = {key: base[key] for key in
              ("name", "version", "description", "author", "homepage", "license", "keywords")}
    return {"$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json", **fields,
            "repository": REPOSITORY, "extensions": {"com.openai": {"interface": interface}}}


def problems(root):
    """Return what would get the package turned away."""
    found = [f"out of sync: {p}" for p in sync_shared.sync(root, check=True)]
    manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    for key in ("name", "version", "description"):
        if not manifest.get(key):
            found.append(f"{MANIFEST}: {key} is empty")
    if len(manifest.get("displayName", "")) > 30:
        found.append(f"{MANIFEST}: displayName is over 30 characters")
    if len(LISTING["shortDescription"]) > 30:
        found.append("listing: shortDescription is over 30 characters")
    if len(LISTING["defaultPrompt"]) > 3 or any(len(p) > 128 for p in LISTING["defaultPrompt"]):
        found.append("listing: use up to three prompts of 128 characters or fewer")
    for skill in sorted(p for p in (root / "skills").iterdir() if p.is_dir()):
        path = skill / "SKILL.md"
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        if not re.search(rf"\A---\nname: {re.escape(skill.name)}\ndescription: \S", text):
            found.append(f"skills/{skill.name}/SKILL.md: name or description is missing or wrong")
    for path in contents(root):
        if path.is_symlink():
            found.append(f"{path.relative_to(root)}: is a symlink")
        if path.suffix != ".png" and path.stat().st_size >= MAX_FILE:
            found.append(f"{path.relative_to(root)}: is 256 KB or more")
    return found


def build(root=ROOT, out=None):
    version = json.loads((root / MANIFEST).read_text(encoding="utf-8"))["version"]
    out = Path(out or root / "dist") / f"whereabouts-{version}.zip"
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        entries = [("plugin.json", (json.dumps(openai_manifest(root), indent=2) + "\n").encode())]
        entries += [(p.relative_to(root).as_posix(), p.read_bytes()) for p in contents(root)]
        for name, data in entries:
            # A fixed date keeps the zip identical when nothing has changed.
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data)
    return out


def main():
    found = problems(ROOT)
    for problem in found:
        print(f"error: {problem}")
    if found:
        return 1
    if not (ROOT / ICON).exists():
        print(f"warning: no {ICON} yet, and both directories need an icon")
    print(f"wrote {build().relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
