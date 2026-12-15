# kepler.gl Interactive Maps

Ask “Turn my pickup locations into an interactive heatmap and give me the HTML file.” This plugin works with Python and the keplergl package. It needs no MCP process. The [skill](skills/interactive-maps/SKILL.md) contains the recipe format and guidance for custom layers.

The bundled renderer uses Python 3.9+ with no third-party packages. For example, run `python3 skills/interactive-maps/scripts/render.py point stores.csv stores.html --color-by visits` from this folder. Custom Python examples may require keplergl==0.4.0. Give it a fresh output filename. The exported HTML contains the dataset, including columns that aren't displayed. Remove sensitive fields before export. Open the file in an online browser with WebGL. CDNs provide scripts and styles and map providers serve background tiles.

Install in Claude Code with `/plugin install kepler-gl-maps --marketplace lixun910/kepler.gl-plugins`.
