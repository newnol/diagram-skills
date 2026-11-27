# Diagram Skills

Diagram Design with official technology logos. Create self-contained HTML and SVG diagrams with bundled templates, export scripts, 236 CNCF SVGs and 18 additional vendor and project assets.

## Pick a skill

| Skill | Use it for |
| --- | --- |
| `diagram-design` | Editorial HTML and SVG, technology logos, and redrawing an existing draw.io file |
| `diagrams-as-code` | Reproducible Python architecture diagrams with Mingrammer Diagrams and Graphviz |

## Install with Agent Skills

Use the Agent Skills CLI to install into a supported agent from your project:

```sh
npx skills add newnol/diagram-skills --skill diagram-design
npx skills add newnol/diagram-skills --skill diagrams-as-code
```

## Install in Claude Code

Run these in a Claude Code session:

```text
/plugin marketplace add newnol/diagram-skills
/plugin install diagram-design@diagram-skills
```

The plugin includes both skills and the upstream import, export and profile commands. A normal clone includes the complete skills, with no submodule initialization or build step. `diagrams-as-code` uses the pinned PyPI package and requires Graphviz at render time.

## Use it

Ask your agent to draw a diagram, for example “Draw the flow from a K3s workload through Tetragon and Vector to Loki and Grafana.” The skill selects official logos for matching technologies by default. See the [technology icon reference](skills/diagram-design/references/technology-icons.md) for matching and fallbacks. Python 3 is required to run the packaged helpers. The PNG and PDF helpers additionally use Playwright.

## Diagrams as Code

[Start with the Python example](skills/diagrams-as-code/examples/cloud_service.py) and [installation and export instructions](skills/diagrams-as-code/references/installation-and-export.md). The skill supports PNG, JPG, SVG, PDF and DOT. Diagram Design imports draw.io input, and both skills currently use other formats for output. Importing an exported SVG into draw.io inserts an image.

## Upstream sources

- [Diagram Design](https://github.com/cathrynlavery/diagram-design/tree/795eec47fd376e5dda0b9e056a49520060cd2f13) by Cathryn Lavery. The MIT license and third-party notices are included.
- [CNCF Artwork](https://github.com/cncf/artwork/tree/921aef4681c989a5dc5a026ef3e5ab56169a0820). The project color SVGs are included under `assets/cncf/` inside the skill. The CNCF notice and Linux Foundation trademark terms apply.
- [Additional icon sources](skills/diagram-design/assets/technology/registry.json). The registry records the upstream source for each bundled asset. Respective brand and trademark terms apply.

- [Mingrammer Diagrams](https://github.com/mingrammer/diagrams) is installed through `diagrams==0.25.1`. Its wheel provides the Python library and provider icons.
