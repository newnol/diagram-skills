#!/usr/bin/env python3
"""Render technology logo slots in self-contained Diagram Design HTML or SVG."""

import argparse
import base64
import json
import math
import struct
from pathlib import Path
import re
import xml.etree.ElementTree as ET

SVG_NS = "http://www.w3.org/2000/svg"
SVG = "{" + SVG_NS + "}"
ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
SVG_TAG = re.compile(r"<!--.*?-->|</?svg\b[^>]*>", re.DOTALL | re.IGNORECASE)
INDEX_ROW = re.compile(r"^\| `([^\x60]+)` \| \[[^\]]+\]\(\.\./assets/cncf/([^/)]+)\) \|$", re.MULTILINE)
ALIASES = {
    "argo cd": "argo",
    "argocd": "argo",
    "flux cd": "flux",
    "fluxcd": "flux",
    "k8s": "kubernetes",
    "opa": "open-policy-agent",
    "otel": "opentelemetry",
}


def normalize(value):
    return " ".join(value.casefold().split())


def icon_index(skill):
    variants = {}
    for project, filename in INDEX_ROW.findall((skill / "references/cncf-icons.md").read_text(encoding="utf-8")):
        variants.setdefault(project, []).append(filename)
    canonical = {}
    short_names = {}
    for project, filenames in variants.items():
        filename = min(filenames, key=lambda name: (
            not name.lower().endswith("-icon-color.svg"),
            "light" not in name.casefold(),
            name.casefold(),
        ))
        entry = (project, filename)
        canonical[normalize(project)] = entry
        short_names.setdefault(normalize(project.rsplit("/", 1)[-1]), []).append(entry)
    for key, entries in short_names.items():
        if len(entries) == 1:
            canonical.setdefault(key, entries[0])
    return canonical


def svg_spans(document):
    depth = 0
    for token in SVG_TAG.finditer(document):
        if token.group().startswith("<!--"):
            continue
        if token.group().startswith("</"):
            depth -= 1
            if depth == 0:
                yield start, token.end()
        elif not token.group().endswith("/>"):
            if depth == 0:
                start = token.start()
            depth += 1
    if depth:
        raise ValueError("Unclosed SVG element")


def inline_logo(raw, project, x, y, width, height):
    """Inline simple official vector artwork with local presentation attributes."""
    logo = ET.fromstring(raw)
    view_box = logo.get("viewBox")
    if not view_box:
        return None
    allowed = {"defs", "style", "title", "desc", "g", "path", "polygon", "polyline", "rect", "circle", "ellipse", "line"}
    if any(node.tag not in {SVG + tag for tag in allowed} for node in logo.iter() if node is not logo):
        return None
    if any("url(" in value or name.endswith("href") for node in logo.iter() for name, value in node.attrib.items()):
        return None
    rules = []
    for style in logo.iter(SVG + "style"):
        css = style.text or ""
        statements = re.findall(r"([^{}]+)\{([^{}]*)\}", css)
        if re.sub(r"[^{}]+\{[^{}]*\}", "", css).strip():
            return None
        for selectors, block in statements:
            classes = [selector.strip() for selector in selectors.split(",")]
            if any(not re.fullmatch(r"\.[\w-]+", selector) for selector in classes):
                return None
            declarations = {}
            for line in block.split(";"):
                if not line.strip():
                    continue
                key, separator, value = line.partition(":")
                if not separator or key.strip() not in {"fill", "fill-rule", "stroke", "stroke-width", "opacity", "clip-rule", "stroke-linecap", "stroke-linejoin"}:
                    return None
                declarations[key.strip()] = value.strip()
            rules.append(({selector[1:] for selector in classes}, declarations))

    ox, oy, vw, vh = map(float, re.split(r"[\s,]+", view_box.strip()))
    factor = min(width / vw, height / vh)
    tx = x + (width - vw * factor) / 2 - ox * factor
    ty = y + (height - vh * factor) / 2 - oy * factor
    result = ET.Element(SVG + "g", {
        "aria-hidden": "true",
        "data-cncf-icon": project,
        "fill": "#000",
        "stroke": "none",
        "transform": f"translate({tx:.8g} {ty:.8g}) scale({factor:.10g})",
    })
    for name in ("fill", "stroke", "fill-rule", "opacity"):
        if name in logo.attrib:
            result.set(name, logo.get(name))
    if "style" in logo.attrib or "class" in logo.attrib:
        return None
    for child in logo:
        if child.tag in {SVG + tag for tag in ("defs", "title", "desc")}:
            continue
        for node in child.iter():
            classes = set(node.attrib.pop("class", "").split())
            node.attrib.pop("id", None)
            for match, declarations in rules:
                if match & classes:
                    node.attrib.update(declarations)
        result.append(child)
    return result if len(result) else None


def technology_index(skill):
    directory = skill / "assets/technology"
    index = {}
    for name, entry in json.loads((directory / "registry.json").read_text(encoding="utf-8")).items():
        for key in (name, *entry["aliases"]):
            index[normalize(key)] = (name, directory / entry["file"], entry)
    return index


def asset_bytes(path):
    raw = path.read_bytes()
    if len(raw) > 2_000_000:
        raise ValueError(f"Icon is larger than 2 MB: {path.name}")
    if path.suffix.lower() == ".png" and raw.startswith(bytes.fromhex("89504e470d0a1a0a")):
        if raw[12:16] != b"IHDR" or len(raw) < 33:
            raise ValueError(f"Invalid PNG: {path.name}")
        width, height = struct.unpack(">II", raw[16:24])
        if not width or not height or width * height > 16_000_000:
            raise ValueError(f"Invalid PNG size: {path.name}")
        return raw, "image/png"
    if path.suffix.lower() != ".svg" or re.search(rb"<!\s*(DOCTYPE|ENTITY)|<\?xml-stylesheet", raw, re.I):
        raise ValueError(f"Unsupported icon file: {path.name}")
    root = ET.fromstring(raw)
    if root.tag != SVG + "svg":
        raise ValueError(f"Expected SVG: {path.name}")
    editor_metadata = {
        "{http://c2pa.org/manifest}manifest",
        "{http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd}namedview",
    }
    removed_metadata = False
    for parent in root.iter():
        for child in list(parent):
            if child.tag in editor_metadata:
                parent.remove(child)
                removed_metadata = True
    forbidden = {"script", "foreignobject", "iframe", "object", "embed", "animate", "animatemotion", "animatetransform", "set"}
    for node in root.iter():
        if node.tag.rsplit("}", 1)[-1].lower() in forbidden or not node.tag.startswith(SVG):
            raise ValueError(f"Unsupported SVG element in {path.name}: {node.tag}")
        for attr, value in node.attrib.items():
            attr = attr.rsplit("}", 1)[-1].lower()
            if attr.startswith("on") or (attr in {"href", "src"} and not re.fullmatch(r"#[\w:.-]+|data:image/(?:png|jpeg|gif|webp);base64,[A-Za-z0-9+/=\s]+", value, re.I)):
                raise ValueError(f"Unsafe SVG reference in {path.name}")
        values = list(node.attrib.values())
        if node.tag == SVG + "style":
            values.append(node.text or "")
        for value in values:
            if re.search(r"@import|expression\s*\(", value, re.I):
                raise ValueError(f"Unsupported SVG CSS in {path.name}")
            for url in re.findall(r"url\s*\(\s*([^)]*)\)", value, re.I):
                if not re.fullmatch(r"#[\w:.-]+", url.strip(" \"'")):
                    raise ValueError(f"External CSS reference in {path.name}")
    return (ET.tostring(root, encoding="utf-8") if removed_metadata else raw), "image/svg+xml"


def render_logo(path, project, slot, options):
    x, y, width, height = (float(slot.get(key, "0")) for key in ("x", "y", "width", "height"))
    if not all(map(math.isfinite, (x, y, width, height))) or width <= 0 or height <= 0:
        raise ValueError(f"Icon slot for {project!r} must have finite coordinates and positive dimensions")
    raw, mime = asset_bytes(path)
    minimum = options.get("min_width", 0)
    if minimum:
        _, _, view_width, view_height = map(float, ET.fromstring(raw).get("viewBox").split())
        if min(width, height * view_width / view_height) < minimum:
            raise ValueError(f"Logo for {project!r} needs at least {minimum}px of rendered width")
    if mime == "image/svg+xml" and not options.get("preserve_original"):
        logo = inline_logo(raw, project, x, y, width, height)
        if logo is not None:
            logo.set("data-technology-icon", project)
            return logo
    return ET.Element(SVG + "image", {
        "aria-hidden": "true",
        "data-technology-icon": project,
        "x": str(x),
        "y": str(y),
        "width": str(width),
        "height": str(height),
        "preserveAspectRatio": "xMidYMid meet",
        "href": f"data:{mime};base64," + base64.b64encode(raw).decode("ascii"),
    })


def embed(document, skill, assets=None):
    cncf = icon_index(skill)
    technology = technology_index(skill)
    assets = assets or {}
    result = []
    offset = 0
    count = 0
    for start, end in svg_spans(document):
        fragment = document[start:end]
        if "data-cncf-project" not in fragment and "data-technology" not in fragment:
            continue
        root = ET.fromstring(fragment)
        changed = False
        for parent in root.iter():
            for position, slot in enumerate(list(parent)):
                if slot.tag != SVG + "rect":
                    continue
                label = slot.get("data-technology", slot.get("data-cncf-project"))
                if label is None:
                    continue
                key = normalize(label)
                cncf_key = ALIASES.get(key, key)
                if cncf_key in cncf:
                    project, filename = cncf[cncf_key]
                    entry = (project, skill / "assets/cncf" / filename, {})
                elif key in technology:
                    entry = technology[key]
                elif key in assets:
                    entry = (key, assets[key], {})
                else:
                    raise ValueError(f"No logo registered for {label!r}. Resolve it from a trusted source or report a generic fallback.")
                logo = render_logo(entry[1], entry[0], slot, entry[2])
                logo.tail = slot.tail
                parent.remove(slot)
                parent.insert(position, logo)
                count += 1
                changed = True
        if changed:
            result.extend((document[offset:start], ET.tostring(root, encoding="unicode")))
            offset = end
    result.append(document[offset:])
    return "".join(result), count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("diagram", type=Path, help="working HTML or SVG file")
    parser.add_argument("--asset", action="append", default=[], metavar="NAME=FILE",
                        help="local SVG/PNG for an exact technology absent from the bundles")
    args = parser.parse_args()
    assets = {}
    for asset in args.asset:
        name, separator, filename = asset.partition("=")
        if not separator or not name.strip() or not filename:
            parser.error("--asset expects NAME=FILE")
        assets[normalize(name)] = Path(filename)
    try:
        document = args.diagram.read_text(encoding="utf-8")
        revised, count = embed(document, Path(__file__).resolve().parents[1], assets)
        if revised != document:
            args.diagram.write_text(revised, encoding="utf-8")
    except (ValueError, OSError, ZeroDivisionError, ET.ParseError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    print(f"Embedded {count} technology icon(s).")


if __name__ == "__main__":
    main()
