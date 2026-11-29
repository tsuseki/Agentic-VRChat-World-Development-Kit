"""Which Unity editor bridge this machine uses: `- unity-bridge: <name>` in .omp/local/config.md."""
import re
from pathlib import Path

BRIDGES = ("mcp-for-unity", "tunasync")
DEFAULT = "mcp-for-unity"
CONFIG = Path(__file__).resolve().parent.parent / "local" / "config.md"


def active_bridge() -> str:
    """The configured bridge, or DEFAULT when the key or the file is missing."""
    if not CONFIG.is_file():
        return DEFAULT
    m = re.search(r"^\s*-\s*unity-bridge:\s*`?([a-z-]+)", CONFIG.read_text(encoding="utf-8"), re.M)
    if not m:
        return DEFAULT
    if m.group(1) not in BRIDGES:
        raise SystemExit(f"{CONFIG}: unity-bridge must be one of {', '.join(BRIDGES)}, got {m.group(1)!r}")
    return m.group(1)
