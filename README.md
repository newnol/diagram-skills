# Diagram Skills

Diagram Design with official technology logos. Create self-contained HTML and SVG diagrams with bundled templates, export scripts, 236 CNCF SVGs and 18 additional vendor and project assets.

## Install the skill

Use the Agent Skills CLI to install into a supported agent from your project:

```sh
npx skills add newnol/diagram-skills --skill diagram-design
```

## Install in Claude Code

Run these in a Claude Code session:

```text
/plugin marketplace add newnol/diagram-skills
/plugin install diagram-design@diagram-skills
```

The marketplace includes the skill and the upstream import, export and profile commands. The skill files are under [skills/diagram-design/](skills/diagram-design/). A normal clone includes the complete skill, with no submodule initialization or build step.

## Use it

Ask your agent to draw a diagram, for example “Draw the flow from a K3s workload through Tetragon and Vector to Loki and Grafana.” The skill selects official logos for matching technologies by default. See the [technology icon reference](skills/diagram-design/references/technology-icons.md) for matching and fallbacks. Python 3 is required to run the packaged helpers. The PNG and PDF helpers additionally use Playwright.

## Upstream sources

- [Diagram Design](https://github.com/cathrynlavery/diagram-design/tree/795eec47fd376e5dda0b9e056a49520060cd2f13) by Cathryn Lavery. The MIT license and third-party notices are included.
- [CNCF Artwork](https://github.com/cncf/artwork/tree/921aef4681c989a5dc5a026ef3e5ab56169a0820). The project color SVGs are included under `assets/cncf/` inside the skill. The CNCF notice and Linux Foundation trademark terms apply.
- [Additional icon sources](skills/diagram-design/assets/technology/registry.json). The registry records the upstream source for each bundled asset. Respective brand and trademark terms apply.
