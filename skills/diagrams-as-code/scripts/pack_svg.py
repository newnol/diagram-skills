#!/usr/bin/env python3
"""Embed local PNG icons in a Graphviz SVG for offline use."""

import argparse
import base64
from importlib.util import find_spec
from pathlib import Path
from urllib.parse import unquote
import xml.etree.ElementTree as ET

SVG = "{http://www.w3.org/2000/svg}"
XLINK = "{http://www.w3.org/1999/xlink}"
PNG = bytes.fromhex("89504e470d0a1a0a")


def pack(source, extra_roots):
    tree = ET.parse(source)
    root = tree.getroot()
    if root.tag != SVG + "svg":
        raise ValueError("expected an SVG document")
    allowed = [source.parent.resolve(), *(path.resolve() for path in extra_roots)]
    spec = find_spec("diagrams")
    if spec and spec.origin:
        allowed.append(Path(spec.origin).resolve().parent.parent / "resources")
    count = 0
    for image in root.iter(SVG + "image"):
        key = "href" if "href" in image.attrib else XLINK + "href"
        value = image.get(key, "")
        if value.startswith("data:image/png;base64,"):
            continue
        if not value or "://" in value or value.startswith(("file:", "data:", "//")):
            raise ValueError(f"expected a local PNG path, got {value!r}")
        path = (source.parent / unquote(value)).resolve()
        if not any(path.is_relative_to(directory) for directory in allowed):
            raise ValueError(f"icon is outside the allowed asset directories: {path}")
        if path.suffix.lower() != ".png" or path.stat().st_size > 4_000_000:
            raise ValueError(f"expected a PNG icon smaller than 4 MB: {path}")
        raw = path.read_bytes()
        if not raw.startswith(PNG):
            raise ValueError(f"invalid PNG signature: {path}")
        image.set(key, "data:image/png;base64," + base64.b64encode(raw).decode("ascii"))
        count += 1
    return tree, count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--asset-root", type=Path, action="append", default=[])
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error("choose an output path different from the source")
    try:
        ET.register_namespace("", SVG[1:-1])
        ET.register_namespace("xlink", XLINK[1:-1])
        tree, count = pack(args.source, args.asset_root)
        tree.write(args.output, encoding="utf-8", xml_declaration=True)
    except (OSError, ValueError, ET.ParseError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    print(f"Embedded {count} PNG icon(s) in {args.output}.")


if __name__ == "__main__":
    main()
