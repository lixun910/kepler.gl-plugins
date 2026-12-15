# kepler.gl Interactive Maps

Ask “Turn my pickup locations into an interactive heatmap and give me the HTML file.” This plugin works with Python and the keplergl package. It needs no MCP process. The [skill](skills/interactive-maps/SKILL.md) contains the recipe format and guidance for custom layers.

Use Python 3.12 with keplergl==0.4.0 for the bundled renderer. Give it a fresh output filename. The exported HTML contains the dataset, including columns that aren't displayed. Remove sensitive fields before export. Open the file in an online browser with WebGL. CDNs provide scripts and styles and map providers serve background tiles.

Install in Claude Code with `/plugin install kepler-gl-maps --marketplace lixun910/kepler.gl-plugins`.
