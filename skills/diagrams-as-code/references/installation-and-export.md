# Installation and export

Mingrammer Diagrams is a Python package that runs Graphviz. The skill pins the published `diagrams==0.25.1` package. Its wheel includes the upstream node catalog and icons. The upstream project is [mingrammer/diagrams](https://github.com/mingrammer/diagrams), MIT-licensed. Review the applicable brand terms when publishing provider artwork. The skill was developed against [upstream source](https://github.com/mingrammer/diagrams/tree/5a9e8af2d4e48ae2bbd002a4c0ca714d5b9219e1) and tested with the pinned wheel.

## Render from source

Install [Graphviz](https://graphviz.org/download/) if `dot -V` is unavailable. Run with Python 3.9 or newer. The commands below assume the working directory is the skill root and a POSIX shell.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
dot -V
.venv/bin/python examples/cloud_service.py out/cloud-service --format png --format svg
.venv/bin/python scripts/pack_svg.py out/cloud-service.svg out/cloud-service-portable.svg
```

On Windows use `.venv\Scripts\python.exe` in place of `.venv/bin/python`.

For custom provider PNGs outside the SVG directory, allow the exact containing directory using `--asset-root path/to/icons`. The helper never fetches remote images. Use the same venv that generated the SVG so it can locate the packaged PNG icons. If the SVG cannot be packed, deliver the verified PNG and Python source instead.

## Format distinctions

| Output | Use |
| --- | --- |
| Python source | Modify nodes, edges and groups, then regenerate the diagram. |
| PNG or JPG | Portable static raster output. |
| SVG | Scalable output. Pack local icon references for sharing or README use. |
| PDF | Static export for print and review. |
| DOT | Graphviz graph source. Some renderers still need access to the referenced icons. |

There is no native editable draw.io export in the pinned package. For Diagram Design's existing draw.io input workflow, use the `diagram-design` skill. Rendering an existing draw.io input to SVG or PNG does not preserve draw.io editing data.
