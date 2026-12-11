"""Install the Unity editor bridge package into a Unity project.

Usage: python install-unity-bridge.py PROJECT_ROOT [--bridge mcp-for-unity|tunasync] [--open-ok]

The bridge defaults to `unity-bridge` in .omp/local/config.md (unset = mcp-for-unity).

mcp-for-unity: adds the pinned git package to Packages/manifest.json, backing the original up as
  manifest.json.before-mcp (keep it until Unity resolved the package, then remove it). Closed
  projects only; for an open project use Package Manager > Add package from git URL with PACKAGE_URL.
tunasync: adds the TunaSync VPM repository and installs the package with vrc-get (must be on PATH).
  Closed projects by default; --open-ok allows an open one, where the editor imports the package
  and reloads the domain on its next refresh (never during a bake or another agent's work).

Wait for any project/package manager operation first. After installation open Unity, wait for
compilation, check the console and confirm the bridge lists the project (TunaSync: approve its
one-time consent dialog). A manifest entry alone is not connectivity.
"""
PACKAGE_URL = "https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity#v10.0.0"
TUNASYNC_REPO = "https://tunasync-studio.github.io/UnityMCP-VCC/vpm/index.json"
TUNASYNC_PACKAGE = "com.tunasync.unity-mcp"

import argparse
import json
import shutil
import subprocess
from pathlib import Path

from bridge_config import BRIDGES, active_bridge


def install_mcp_for_unity(project: Path) -> None:
    manifest = project / "Packages/manifest.json"
    original = manifest.read_bytes()
    data = json.loads(original.decode("utf-8-sig"))
    dependencies = data["dependencies"]
    name = "com.coplaydev.unity-mcp"
    if name in dependencies:
        print("MCP for Unity dependency already present; unchanged")
        return
    dependencies[name] = PACKAGE_URL
    backup = manifest.with_name("manifest.json.before-mcp")
    with backup.open("xb") as stream:
        stream.write(original)
    if manifest.read_bytes() != original:
        raise SystemExit("Manifest changed during setup; stopped without overwriting")
    manifest.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print("MCP for Unity dependency added; open Unity to resolve and compile it")


def install_tunasync(project: Path) -> None:
    vrc_get = shutil.which("vrc-get")
    if not vrc_get:
        raise SystemExit("vrc-get is not on PATH; install it or add the package in ALCOM/VCC")
    locked = json.loads((project / "Packages/vpm-manifest.json").read_text(encoding="utf-8-sig")).get("locked", {})
    if TUNASYNC_PACKAGE in locked:
        print(f"{TUNASYNC_PACKAGE} {locked[TUNASYNC_PACKAGE].get('version')} already installed; unchanged")
        return
    repos = subprocess.run([vrc_get, "repo", "list"], capture_output=True, text=True).stdout
    if TUNASYNC_REPO.rsplit("/vpm/", 1)[0] not in repos:
        subprocess.run([vrc_get, "repo", "add", TUNASYNC_REPO], check=True)
    # Other repositories in the user's list may fail to fetch; only this package's result matters.
    subprocess.run([vrc_get, "install", TUNASYNC_PACKAGE, "-y"], cwd=project)
    locked = json.loads((project / "Packages/vpm-manifest.json").read_text(encoding="utf-8-sig")).get("locked", {})
    if TUNASYNC_PACKAGE not in locked:
        raise SystemExit(f"vrc-get did not install {TUNASYNC_PACKAGE}; see its output above")
    print(f"{TUNASYNC_PACKAGE} {locked[TUNASYNC_PACKAGE].get('version')} installed; open Unity and approve the consent dialog")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project", type=Path)
    parser.add_argument("--bridge", choices=BRIDGES)
    parser.add_argument("--open-ok", action="store_true", help="tunasync only: allow an open editor")
    args = parser.parse_args()
    bridge = args.bridge or active_bridge()
    project = args.project.resolve()
    if not (project / "ProjectSettings/ProjectVersion.txt").is_file():
        raise SystemExit("Not a Unity project")
    if (project / "Temp/UnityLockfile").exists() and not (bridge == "tunasync" and args.open_ok):
        raise SystemExit("Unity lock exists; close the editor (tunasync: or pass --open-ok when it is idle)")
    (install_tunasync if bridge == "tunasync" else install_mcp_for_unity)(project)


if __name__ == "__main__":
    main()
