#!/usr/bin/env python3
"""Render CNCF icon slots in a self-contained Diagram Design HTML or SVG."""

import argparse
import base64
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


def render_logo(raw, project, slot):
    x, y, width, height = (float(slot.get(key, "0")) for key in ("x", "y", "width", "height"))
    if width <= 0 or height <= 0:
        raise ValueError(f"Icon slot for {project!r} must have positive width and height")
    logo = inline_logo(raw, project, x, y, width, height)
    if logo is not None:
        return logo
    return ET.Element(SVG + "image", {
        "aria-hidden": "true",
        "data-cncf-icon": project,
        "x": str(x),
        "y": str(y),
        "width": str(width),
        "height": str(height),
        "preserveAspectRatio": "xMidYMid meet",
        "href": "data:image/svg+xml;base64," + base64.b64encode(raw).decode("ascii"),
    })


def embed(document, skill):
    index = icon_index(skill)
    result = []
    offset = 0
    count = 0
    for start, end in svg_spans(document):
        fragment = document[start:end]
        if "data-cncf-project" not in fragment:
            continue
        root = ET.fromstring(fragment)
        for parent in root.iter():
            for position, slot in enumerate(list(parent)):
                if slot.tag != SVG + "rect" or "data-cncf-project" not in slot.attrib:
                    continue
                key = normalize(slot.get("data-cncf-project"))
                key = ALIASES.get(key, key)
                if key not in index:
                    raise ValueError(f"Unknown CNCF project {key!r}. Use a supported project key or a neutral pictogram.")
                project, filename = index[key]
                raw = (skill / "assets/cncf" / filename).read_bytes()
                logo = render_logo(raw, project, slot)
                logo.tail = slot.tail
                parent.remove(slot)
                parent.insert(position, logo)
                count += 1
        result.extend((document[offset:start], ET.tostring(root, encoding="unicode")))
        offset = end
    result.append(document[offset:])
    return "".join(result), count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("diagram", type=Path, help="working HTML or SVG file")
    args = parser.parse_args()
    try:
        document = args.diagram.read_text(encoding="utf-8")
        revised, count = embed(document, Path(__file__).resolve().parents[1])
        if revised != document:
            args.diagram.write_text(revised, encoding="utf-8")
    except (ValueError, OSError, ET.ParseError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    print(f"Embedded {count} CNCF icon(s).")


if __name__ == "__main__":
    main()
