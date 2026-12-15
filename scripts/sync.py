"""Refresh MIT-licensed assets and reference material from a reviewed upstream commit."""
from pathlib import Path
from subprocess import check_output
import sys

ROOT = Path(__file__).resolve().parents[1] / "plugins"
REV = "a136cf4d040d72c52ac334a9383ae67e07ca0588"
PREFIX = "plugins/kepler.gl/"

def git(*args):
    return check_output(["git", "-C", sys.argv[1], *args])

for raw in git("ls-tree", "-r", "--name-only", REV, PREFIX).decode().splitlines():
    path = raw.removeprefix(PREFIX)
    if path.startswith("assets/"):
        targets = [p / path for p in ROOT.glob("kepler-gl-*")]
    elif path.startswith("skills/keplergl-python/references/"):
        targets = [ROOT / "kepler-gl-maps/skills/interactive-maps/references" / Path(path).name]
    else:
        continue
    data = git("show", f"{REV}:{raw}")
    for dest in targets:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)

# Some clients freeze their tool list before the page connects.
fallback = ROOT / "kepler-gl-live/skills/live-map/references/map-management.md"
fallback.parent.mkdir(parents=True, exist_ok=True)
fallback.write_bytes(git("show", f"{REV}:src/mcp/skill/kepler/SKILL.md"))
