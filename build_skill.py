#!/usr/bin/env python3
"""Build a standalone Diagram Design skill from the pinned submodules."""

import argparse
from pathlib import Path
import re
import shutil


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for the assembled skill")
    args = parser.parse_args()
    repo = Path(__file__).resolve().parent
    upstream = repo / "upstream/diagram-design/skills/diagram-design"
    artwork = repo / "upstream/cncf-artwork"
    overlays = repo / "custom/skills/diagram-design"
    output = args.output.resolve()
    if output.exists():
        parser.error("output directory already exists")
    index = (overlays / "references/cncf-icons.md").read_text(encoding="utf-8")
    entries = re.findall(r"^\| `([^\x60]+)` \| \[[^\]]+\]\(\.\./assets/cncf/([^/)]+)\) \|$", index, re.MULTILINE)
    if not entries or not (upstream / "SKILL.md").is_file() or not (artwork / "LICENSE.md").is_file():
        parser.error("initialize the two upstream submodules first")
    sources = [(artwork / "projects" / project / "icon/color" / filename, filename) for project, filename in entries]
    for source, _ in sources:
        if not source.is_file():
            parser.error(f"missing artwork: {source.relative_to(repo)}")
    shutil.copytree(upstream, output)
    shutil.copytree(overlays, output, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    asset_dir = output / "assets/cncf"
    asset_dir.mkdir()
    shutil.copyfile(artwork / "LICENSE.md", asset_dir / "LICENSE.md")
    for source, filename in sources:
        data = source.read_bytes()
        if filename == "kuadrant-icon-color.svg":
            data = re.sub(rb"<!DOCTYPE svg PUBLIC [^>]+>\r?\n", b"", data, count=1)
        (asset_dir / filename).write_bytes(data)
    print(f"Built {output} with {len(entries)} official CNCF icons.")


if __name__ == "__main__":
    main()
