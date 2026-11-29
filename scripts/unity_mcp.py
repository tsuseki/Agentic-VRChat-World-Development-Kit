#!/usr/bin/env python3
"""Minimal stdio MCP client for the Unity editor bridge (MCP for Unity or TunaSync Unity MCP).

Lets an agent (or you, from a shell) call a single bridge tool without an
MCP-capable host. Tool names are the bridge product's own (see
.omp/skills/unity-editor-bridge/SKILL.md, section 0).

The bridge is `unity-bridge` in .omp/local/config.md (unset = mcp-for-unity);
`--bridge <name>` as the first argument overrides it.

Requirements:
  - The bridge's Unity package installed in the project (install-unity-bridge.py)
    and the project open in the Editor with the bridge running.
  - mcp-for-unity: uv with `uvx` on PATH (https://docs.astral.sh/uv/) and the
    server package already in the uv cache: the command uses --offline, so run
    `uvx --from mcpforunityserver==10.0.0 mcp-for-unity --transport stdio`
    once while online, or remove "--offline" below. The server version is
    pinned to the same tag as PACKAGE_URL in install-unity-bridge.py; bump both
    together.
  - tunasync: Node 20.19+ with `npx` on PATH.

Usage:
  python unity_mcp.py [--bridge <name>] --list
  python unity_mcp.py [--bridge <name>] --schema <tool_name>
  python unity_mcp.py [--bridge <name>] <tool_name> [json_args]
  python unity_mcp.py [--bridge <name>] <tool_name> --args-file <path.json>

Spawns the same server an MCP client would, does the MCP
handshake, calls one tool, prints the result text, exits. Exit code is 1 when
the tool reports an error.
"""
import json
import shutil
import subprocess
import sys
import threading
import time

from bridge_config import BRIDGES, active_bridge

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SERVER_CMDS = {
    "mcp-for-unity": [
        shutil.which("uvx") or "uvx",
        "--offline",
        "--from", "mcpforunityserver==10.0.0",  # same tag as install-unity-bridge.py PACKAGE_URL
        "mcp-for-unity", "--transport", "stdio",
    ],
    "tunasync": [shutil.which("npx") or "npx", "-y", "tunasync-unity-mcp"],
}

TIMEOUT = 180  # some Unity ops (imports, bakes) are slow


class McpClient:
    def __init__(self, bridge):
        self.proc = subprocess.Popen(
            SERVER_CMDS[bridge], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, text=True, encoding="utf-8", bufsize=1)
        self.next_id = 1
        self.responses = {}
        self.lock = threading.Condition()
        self.reader = threading.Thread(target=self._read_loop, daemon=True)
        self.reader.start()

    def _read_loop(self):
        for line in self.proc.stdout:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue
            if "id" in msg and ("result" in msg or "error" in msg):
                with self.lock:
                    self.responses[msg["id"]] = msg
                    self.lock.notify_all()

    def _send(self, obj):
        self.proc.stdin.write(json.dumps(obj) + "\n")
        self.proc.stdin.flush()

    def request(self, method, params=None, timeout=TIMEOUT):
        rid = self.next_id
        self.next_id += 1
        req = {"jsonrpc": "2.0", "id": rid, "method": method}
        if params is not None:
            req["params"] = params
        self._send(req)
        deadline = time.time() + timeout
        with self.lock:
            while rid not in self.responses:
                remaining = deadline - time.time()
                if remaining <= 0:
                    raise TimeoutError(f"no response to {method} within {timeout}s")
                self.lock.wait(remaining)
            return self.responses.pop(rid)

    def notify(self, method, params=None):
        obj = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            obj["params"] = params
        self._send(obj)

    def handshake(self):
        r = self.request("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "unity-mcp-cli", "version": "1.0"},
        }, timeout=60)
        if "error" in r:
            raise RuntimeError(f"initialize failed: {r['error']}")
        self.notify("notifications/initialized")

    def close(self):
        try:
            self.proc.stdin.close()
        except Exception:
            pass
        try:
            self.proc.wait(timeout=5)
        except Exception:
            self.proc.kill()


def main():
    args = sys.argv[1:]
    bridge = None
    if len(args) >= 2 and args[0] == "--bridge":
        if args[1] not in BRIDGES:
            print(f"--bridge must be one of {', '.join(BRIDGES)}")
            return 2
        bridge, args = args[1], args[2:]
    if not args:
        print(__doc__)
        return 2

    client = McpClient(bridge or active_bridge())
    try:
        client.handshake()
        if args[0] == "--list":
            r = client.request("tools/list", {})
            tools = r.get("result", {}).get("tools", [])
            for t in tools:
                desc = (t.get("description") or "").split("\n")[0][:110]
                print(f"{t['name']}: {desc}")
            return 0

        if args[0] == "--schema":
            r = client.request("tools/list", {})
            tools = r.get("result", {}).get("tools", [])
            for t in tools:
                if t["name"] == args[1]:
                    print(json.dumps(t, indent=2))
                    return 0
            print(f"tool {args[1]} not found")
            return 1

        tool = args[0]
        tool_args = {}
        if len(args) >= 3 and args[1] == "--args-file":
            with open(args[2], encoding="utf-8-sig") as f:
                tool_args = json.load(f)
        elif len(args) >= 2:
            tool_args = json.loads(args[1])

        r = client.request("tools/call", {"name": tool, "arguments": tool_args})
        if "error" in r:
            print(json.dumps(r["error"], indent=2))
            return 1
        result = r["result"]
        for item in result.get("content", []):
            if item.get("type") == "text":
                print(item["text"])
            else:
                print(json.dumps(item))
        return 1 if result.get("isError") else 0
    finally:
        client.close()


if __name__ == "__main__":
    sys.exit(main())
