# Technology icons

Resolve logos while planning the diagram, even if the prompt does not mention icons. Check every named technology in a node or section header. Match its identity, including qualifiers such as AWS or Google Cloud. Keep the text label unless a wordmark already supplies it, and leave generic roles and actions as pictograms.

## Resolve the asset

1. Look up the project in the [CNCF index](cncf-icons.md) and the bundled [technology registry](../assets/technology/registry.json). The registry records aliases and original sources. The bundles cover Tetragon, MITRE ATT&CK®, Grafana, Loki, Alloy, Vector, and selected AWS and Google Cloud services. Use the Tetragon shield asset for compact nodes. Set aside a wide space on a light background for the original MITRE ATT&CK® lockup, with at least 73 SVG pixels of rendered width.
2. If unmatched, search the named project's official website, branding page or source repo. For a cloud service, search the [AWS Architecture Icons](https://aws.amazon.com/architecture/icons/) or [Google Cloud product icons](https://cloud.google.com/icons/) catalog by exact service name.
3. If the official source is unavailable, look for verified artwork in [Dashboard Icons](https://github.com/homarr-labs/dashboard-icons), [Devicon](https://github.com/devicons/devicon), or [Simple Icons](https://github.com/simple-icons/simple-icons). Verify the identity, source, applicable terms, colors and form. A third-party variant is useful only when it accurately represents the technology. Prefer a documented first-party asset.
4. Use a neutral pictogram with a readable label if an appropriate asset remains unavailable. Name the technologies that used a generic fallback when handing off the diagram.

Keep downloaded assets and source URLs together in a reusable local project cache such as `.diagram-design-icons/` when the workspace persists. Use SVG or a publisher-provided PNG. Do not use externally linked logos inside deliverables. Consult each publisher's terms. Refer to [MITRE branding](https://attack.mitre.org/resources/legal-and-branding/) and the [Grafana Labs trademark policy](https://grafana.com/trademark-policy/) as applicable. Do not imply affiliation, endorsement or sponsorship.

## Render

Place an SVG slot where each resolved logo belongs, generally to the left of a legible project name. Use a wider slot for wordmarks.

```svg
<rect data-technology="tetragon" x="120" y="80" width="24" height="24" fill="none"/>
<rect data-technology="mitre att&amp;ck" x="120" y="120" width="145" height="24" fill="none"/>
```

Run the packaged renderer before geometry checks, preview or export:

```sh
python3 "<skill-root>/scripts/embed_cncf_icons.py" diagram.html
python3 "<skill-root>/scripts/embed_cncf_icons.py" another.html --asset 'Project Name=.diagram-design-icons/project.svg'
```

The renderer uses the bundled registries first. It checks local assets before embedding, inlines compatible vector geometry, and embeds PNGs and complex SVGs offline. If no executor is available, embed the verified source locally in the SVG when practical. Verify expected logos and confirm no unrendered slot remains. Use the PNG companion for destinations that cannot display or sanitize away embedded SVG images.
