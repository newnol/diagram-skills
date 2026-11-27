---
name: diagrams-as-code
description: Build reproducible cloud and infrastructure architecture diagrams as Python code using Mingrammer Diagrams and Graphviz. Use for Python diagram source, Graphviz automatic layout, cloud provider node catalogs, or repeatable diagram generation in CI.
---
# Diagrams as Code

Use Mingrammer Diagrams for architectural diagrams whose source should be editable Python. Use Diagram Design for editorial HTML/SVG, bespoke layout, or redrawing an existing draw.io file.

1. Identify the actual components, boundaries and connection directions from the provided inputs. Select node classes from the installed `diagrams` package or the [upstream catalog](https://diagrams.mingrammer.com/docs/nodes/aws). Verify imports. Use `diagrams.custom.Custom` with a local PNG when an exact class is absent. Preserve a short name and never substitute a different product's logo.
2. Read [installation and export](references/installation-and-export.md). Use Python 3.9+ and verify that `dot -V` works. Install the pinned package from [requirements.txt](requirements.txt) in an isolated venv if needed.
3. Write a Python source file. Use `Diagram(..., show=False, filename=...)`, `Cluster` for real boundaries, and `Edge(label=...)` for meaningful transitions. Use the user-requested formats. For a README default to PNG, or deliver an SVG with embedded icons when scalable output is requested. Start with the [runnable example](examples/cloud_service.py).
4. Run the source yourself when the environment supports it. Inspect the rendered output for clipping, node placement and incorrect directions. For SVG intended for GitHub, sharing, or offline use, run [pack_svg.py](scripts/pack_svg.py) to embed Graphviz's local PNG references. Default to PNG if SVG embedding cannot be verified.
5. Return the Python source and requested, verified artifacts. Native outputs are PNG, JPG, SVG, PDF and DOT. If a user needs an editable `.drawio` file, explain that these exporters do not supply one. A rendered SVG inserted into draw.io is a single image. Do not rename a rendered output to `.drawio` or represent it as editable nodes and edges.
