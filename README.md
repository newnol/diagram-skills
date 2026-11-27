# Diagram Skills

A customized Diagram Design skill for cloud-native diagrams. Matching project nodes and headers use official CNCF color logos by default.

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

The build assembles `SKILL.md`, templates, export scripts, and 236 official SVGs into `build/diagram-design`. Use that folder with an Agent Skills host. The custom workflow uses `scripts/embed_cncf_icons.py` before preview or export. Projects without a matching CNCF asset use a neutral pictogram with a text label.

Each submodule is pinned to a specific upstream commit. Diagram Design provides the skill, templates, and export scripts. CNCF Artwork provides project logos. The square color SVGs are typically under `projects/<project>/icon/color/`.

The upstream licenses and notices apply to their respective files. Follow the [CNCF brand guidelines](https://www.cncf.io/brand-guidelines/) and the [Linux Foundation trademark usage guidelines](https://www.linuxfoundation.org/trademark-usage/) when using project logos.
