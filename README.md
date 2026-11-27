# Diagram Skills

A customized Diagram Design skill for cloud-native diagrams. Matching technology nodes and headers use official logos by default. The skill checks the bundled CNCF and vendor catalogs first.

| Submodule | Upstream |
| --- | --- |
| `upstream/diagram-design` | [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) |
| `upstream/cncf-artwork` | [cncf/artwork](https://github.com/cncf/artwork) |

## Build the custom skill

```sh
git clone --recurse-submodules https://github.com/newnol/diagram-skills.git
cd diagram-skills
python3 build_skill.py ./build/diagram-design
```

The build assembles `SKILL.md`, templates, export scripts, 236 CNCF SVGs, and 18 vendor or project logo assets into `build/diagram-design`. Use that folder with an Agent Skills host. The custom workflow uses `scripts/embed_cncf_icons.py` before preview or export. For technologies outside the bundles, see the [technology icon resolution workflow](custom/skills/diagram-design/references/technology-icons.md).

Each submodule is pinned to a specific upstream commit. Diagram Design provides the skill, templates, and export scripts. CNCF Artwork provides project logos. The square color SVGs are typically under `projects/<project>/icon/color/`.

The upstream licenses and notices apply to their respective files. Follow the [CNCF brand guidelines](https://www.cncf.io/brand-guidelines/) and the [Linux Foundation trademark usage guidelines](https://www.linuxfoundation.org/trademark-usage/) when using project logos.
