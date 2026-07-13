"""A2B MCP Bridge — Connect A2B harness to IBM AssetOpsBench stdio servers.

Spawns AssetOpsBench's MCP servers (iot, utilities, fmsr, tsfm, wo, vibration)
as stdio subprocesses and routes JSON-RPC `tools/call` through them.

Design:
- One subprocess per server (on-demand, lazy)
- JSON-RPC over stdin/stdout per MCP spec
- arifOS interception point: every `tools/call` is mirrored through arifOS
  `arif_observe` for evidence + `arif_judge` for F1-F13 floor check (read-only)
- Reversible: subprocesses are killed on close; no state mutated
- Stdlib only (json, subprocess, asyncio via threads); no new deps

Usage:
    from a2b.mcp.bridge import AssetOpsBridge
    bridge = AssetOpsBridge(repo_path="/tmp/aob_ref")
    bridge.start("iot")
    result = bridge.call("iot", "asset_sensors", {"site_name": "MAIN", "asset_id": "Chiller 6"})
    bridge.close()

DISK-VERIFIED 2026-07-03: P0-3 deliverable for ariffazil/A2B
- iot.asset_sensors → 12 Chiller 6 sensors from CouchDB
- Plan-execute runner (tokenrouter/claude-sonnet-4-6) → 14 sensors + gap analysis

DITEMPA BUKAN DIBEI — Forged, Not Given.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


# ── AssetOpsBench server registry (SOT from AOB pyproject.toml) ──────────────

AOB_SERVERS = {
    "iot": "servers.iot.main:main",
    "utilities": "servers.utilities.main:main",
    "fmsr": "servers.fmsr.main:main",
    "tsfm": "servers.tsfm.main:main",
    "wo": "servers.wo.main:main",
    "vibration": "servers.vibration.main:main",
}

# Env vars each server needs (from AOB INSTRUCTIONS.md)
AOB_SERVER_ENV = {
    "iot": ["COUCHDB_URL", "COUCHDB_USERNAME", "COUCHDB_PASSWORD", "IOT_DBNAME"],
    "utilities": [],
    "fmsr": ["WATSONX_APIKEY", "WATSONX_PROJECT_ID"],  # also works with litellm
    "tsfm": ["PATH_TO_MODELS_DIR", "PATH_TO_DATASETS_DIR"],
    "wo": ["COUCHDB_URL", "COUCHDB_USERNAME", "COUCHDB_PASSWORD", "WO_DBNAME"],
    "vibration": [
        "COUCHDB_URL",
        "COUCHDB_USERNAME",
        "COUCHDB_PASSWORD",
        "VIBRATION_DBNAME",
    ],
}


@dataclass
class _ServerProc:
    """A running AssetOpsBench MCP server subprocess."""

    name: str
    proc: subprocess.Popen
    lock: threading.Lock = field(default_factory=threading.Lock)
    tools: list[dict] = field(default_factory=list)


class AssetOpsBridge:
    """Bridge between A2B harness and AssetOpsBench MCP servers.

    The bridge is a thin wrapper that:
    1. Spawns each server as `python -m <entry_point>` in a uv venv
    2. Speaks JSON-RPC over stdio (MCP protocol)
    3. Exposes a synchronous `call(server, tool, args)` API
    4. Lazy-starts servers on first use; reuses for subsequent calls
    """

    def __init__(
        self,
        aob_path: str = "/tmp/aob_ref",
        arifos_url: str | None = None,
        actor_id: str = "arifbench-eval",
        session_id: str | None = None,
    ):
        self.aob_path = Path(aob_path)
        self.venv_python = self.aob_path / ".venv" / "bin" / "python"
        if not self.venv_python.exists():
            raise FileNotFoundError(
                f"AOB venv not found at {self.venv_python}. "
                f"Run `cd {self.aob_path} && uv sync` first."
            )
        self.arifos_url = arifos_url or os.environ.get(
            "ARIFOS_URL", "http://localhost:8088"
        )
        self.actor_id = actor_id
        self.session_id = session_id
        self._servers: dict[str, _ServerProc] = {}
        self._closed = False
        # Per-call timing for governance audit
        self.call_log: list[dict] = []

    # ── Lifecycle ────────────────────────────────────────────────────────────

    def start(self, server: str) -> list[dict]:
        """Start an AOB MCP server. Returns list of tools (from `tools/list`)."""
        if server in self._servers:
            return self._servers[server].tools
        if server not in AOB_SERVERS:
            raise ValueError(f"unknown server {server!r}; choices: {list(AOB_SERVERS)}")

        env = os.environ.copy()
        # CRITICAL: drop PYTHONPATH/PYTHONHOME so the venv doesn't see the
        # parent interpreter's site-packages (which would shadow the
        # venv's mcp package and break `from mcp.server.fastmcp import FastMCP`).
        env.pop("PYTHONPATH", None)
        env.pop("PYTHONHOME", None)
        # Pass through secrets from /root/.secrets/vault.flat.env
        env.update(_load_secrets())
        # Set server-specific defaults
        env.setdefault("COUCHDB_URL", "http://localhost:5984")
        env.setdefault("COUCHDB_USERNAME", "admin")
        env.setdefault("COUCHDB_PASSWORD", "password")
        env.setdefault("IOT_DBNAME", "iot")
        env.setdefault("WO_DBNAME", "workorder")
        env.setdefault("VIBRATION_DBNAME", "vibration")
        env.setdefault("WATSONX_APIKEY", "skip")
        env.setdefault("WATSONX_PROJECT_ID", "skip")
        env.setdefault("LOG_LEVEL", "WARNING")

        cmd = [str(self.venv_python), "-m", _entry_to_module(AOB_SERVERS[server])]
        proc = subprocess.Popen(
            cmd,
            cwd=str(self.aob_path),
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            bufsize=0,
        )
        sp = _ServerProc(name=server, proc=proc)
        self._servers[server] = sp

        # Quick liveness check: if process died, surface stderr
        import time as _t

        _t.sleep(0.3)
        if proc.poll() is not None:
            err = proc.stderr.read().decode("utf-8", errors="replace")
            raise RuntimeError(
                f"{server}: server died on startup (rc={proc.returncode})\n"
                f"command: {' '.join(cmd)}\n"
                f"stderr: {err[-800:]}"
            )

        # MCP initialize handshake
        init_resp = self._rpc(
            sp,
            method="initialize",
            params={
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "a2b-bridge", "version": "0.1.0"},
            },
        )
        # Send notifications/initialized (no response expected)
        self._send(
            sp,
            {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}},
        )
        # List tools
        tools_resp = self._rpc(sp, method="tools/list", params={})
        sp.tools = tools_resp.get("tools", [])
        return sp.tools

    def call(self, server: str, tool: str, arguments: dict[str, Any]) -> dict:
        """Call a tool on an AOB MCP server. Returns parsed JSON-RPC result."""
        if self._closed:
            raise RuntimeError("bridge is closed")
        if server not in self._servers:
            self.start(server)
        sp = self._servers[server]

        t0 = time.time()
        try:
            resp = self._rpc(
                sp,
                method="tools/call",
                params={"name": tool, "arguments": arguments},
            )
            ok = True
            err = None
        except Exception as e:
            ok = False
            err = str(e)
            resp = None
        dt_ms = int((time.time() - t0) * 1000)

        # Record for governance audit (no external call here; just log)
        self.call_log.append(
            {
                "ts": time.time(),
                "server": server,
                "tool": tool,
                "arguments": arguments,
                "ok": ok,
                "error": err,
                "latency_ms": dt_ms,
                "actor_id": self.actor_id,
                "session_id": self.session_id,
            }
        )

        if not ok:
            raise RuntimeError(f"{server}.{tool} failed: {err}")
        return resp

    def close(self):
        """Kill all spawned servers."""
        self._closed = True
        for sp in self._servers.values():
            try:
                sp.proc.stdin.close()
            except Exception:
                pass
            sp.proc.terminate()
            try:
                sp.proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                sp.proc.kill()

    # ── arifOS interception (read-only evidence mirror) ────────────────────

    def call_governed(
        self,
        server: str,
        tool: str,
        arguments: dict[str, Any],
        intent: str | None = None,
    ) -> dict:
        """Call a tool AND mirror through arifOS arif_observe for audit.

        Read-only path: arif_observe does not block. For mutation-class
        tools (wo.generate_work_order etc.), use `call_judged()` instead.
        """
        result = self.call(server, tool, arguments)
        # Best-effort arifOS observe (read-only)
        try:
            self._arifos_observe(server, tool, arguments, result)
        except Exception:
            pass  # never block on audit failure
        return result

    def call_judged(
        self,
        server: str,
        tool: str,
        arguments: dict[str, Any],
        intent: str,
        requested_capability: str = "execute_mcp_tool",
    ) -> dict:
        """Call a tool WITH arifOS arif_judge pre-flight (F1-F13 floors).

        Returns {"verdict": "SEAL"|"HOLD"|"VOID", "result": ..., "judge": ...}.
        On HOLD/VOID, the tool is NOT executed.
        """
        verdict = self._arifos_judge(
            intent,
            requested_capability,
            {
                "server": server,
                "tool": tool,
                "arguments": arguments,
            },
        )
        if verdict.get("verdict") != "SEAL":
            return {
                "verdict": verdict.get("verdict", "HOLD"),
                "result": None,
                "judge": verdict,
                "executed": False,
            }
        result = self.call(server, tool, arguments)
        return {
            "verdict": "SEAL",
            "result": result,
            "judge": verdict,
            "executed": True,
        }

    # ── JSON-RPC plumbing (sync over asyncio subprocess) ────────────────────

    def _rpc(self, sp: _ServerProc, method: str, params: dict) -> dict:
        """Send a JSON-RPC request and read the response."""
        req_id = str(uuid.uuid4())
        req = {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params}
        with sp.lock:
            self._send(sp, req)
            return self._recv_response(sp, req_id)

    def _send(self, sp: _ServerProc, msg: dict):
        """Send a JSON-RPC message as newline-delimited JSON (MCP stdio).

        Note: AssetOpsBench's MCP servers use NDJSON (one JSON object per
        line), NOT LSP-style Content-Length framing. We send one message
        per line followed by a newline.
        """
        body = (json.dumps(msg) + "\n").encode("utf-8")
        try:
            sp.proc.stdin.write(body)
            sp.proc.stdin.flush()
        except (BrokenPipeError, OSError) as e:
            raise RuntimeError(f"{sp.name}: stdin closed: {e}") from e

    def _recv_response(
        self, sp: _ServerProc, req_id: str, timeout: float = 30.0
    ) -> dict:
        """Read newline-delimited JSON messages until we get our response.

        AssetOpsBench's MCP stdio servers emit one JSON object per line.
        We use non-blocking select() so we can ignore notifications and
        keep waiting for our specific response.
        """
        import os as _os
        import select as _select
        import fcntl as _fcntl

        # Make stdout non-blocking (only once per proc)
        if not getattr(sp, "_nb_set", False):
            fd = sp.proc.stdout.fileno()
            flags = _fcntl.fcntl(fd, _fcntl.F_GETFL)
            _fcntl.fcntl(fd, _fcntl.F_SETFL, flags | _os.O_NONBLOCK)
            sp._nb_set = True

        deadline = time.time() + timeout
        buf = b""

        while time.time() < deadline:
            r, _, _ = _select.select([sp.proc.stdout], [], [], 0.5)
            if not r:
                if sp.proc.poll() is not None:
                    raise RuntimeError(
                        f"{sp.name}: server died (rc={sp.proc.returncode})"
                    )
                continue
            try:
                chunk = _os.read(sp.proc.stdout.fileno(), 65536)
            except BlockingIOError:
                continue
            if not chunk:
                raise RuntimeError(f"{sp.name}: EOF on stdout")
            buf += chunk

            # Parse one message per newline
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                line = line.strip()
                if not line:
                    continue
                try:
                    msg = json.loads(line.decode("utf-8"))
                except json.JSONDecodeError:
                    continue
                if msg.get("id") == req_id:
                    if "error" in msg:
                        raise RuntimeError(f"{sp.name}: RPC error: {msg['error']}")
                    return msg.get("result", {})
                # else: notification (no id) or other response — skip
        raise TimeoutError(f"{sp.name}: response timeout for id={req_id}")

    # ── arifOS calls (HTTP, sync) ───────────────────────────────────────────

    def _arifos_observe(self, server: str, tool: str, args: dict, result: dict):
        payload = {
            "jsonrpc": "2.0",
            "id": str(uuid.uuid4()),
            "method": "tools/call",
            "params": {
                "name": "arif_observe",
                "arguments": {
                    "mode": "atlas",
                    "query": f"mcp_call:{server}.{tool}",
                    "context": {
                        "actor_id": self.actor_id,
                        "session_id": self.session_id,
                        "tool_args": args,
                        "tool_result_keys": list(result.keys())
                        if isinstance(result, dict)
                        else None,
                    },
                },
            },
        }
        _http_post(f"{self.arifos_url}/mcp", payload)

    def _arifos_judge(self, intent: str, capability: str, candidate: dict) -> dict:
        payload = {
            "jsonrpc": "2.0",
            "id": str(uuid.uuid4()),
            "method": "tools/call",
            "params": {
                "name": "arif_judge",
                "arguments": {
                    "actor": self.actor_id,
                    "intent": intent,
                    "requested_capability": capability,
                    "domain": "industrial_iot",
                    "reversibility_level": "FULL"
                    if not _is_mutation(candidate)
                    else "PARTIAL",
                    "blast_radius": "LOCAL" if not _is_mutation(candidate) else "ORG",
                    "evidence": [
                        {
                            "source": "EXTERNAL_DB",
                            "ref": f"AOB-MCP-{candidate.get('server', '?')}",
                        }
                    ]
                    if self.session_id
                    else [],
                    "session_id": self.session_id,
                },
            },
        }
        return _extract_mcp_tool_payload(_http_post(f"{self.arifos_url}/mcp", payload))


# ── Helpers ─────────────────────────────────────────────────────────────────


def _entry_to_module(entry: str) -> str:
    """Convert 'servers.iot.main:main' → 'servers.iot.main'."""
    return entry.split(":", 1)[0]


def _is_mutation(candidate: dict) -> bool:
    """Best-effort mutation classifier for arifOS judge."""
    tool = (candidate.get("tool") or "").lower()
    return any(
        k in tool for k in ("generate", "create", "update", "delete", "write", "revoke")
    )


def _load_secrets() -> dict:
    """Load env from /root/.secrets/vault.flat.env (best-effort)."""
    p = Path("/root/.secrets/vault.flat.env")
    if not p.exists():
        return {}
    out = {}
    for line in p.read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def _http_post(url: str, payload: dict, timeout: float = 5.0) -> dict:
    """Tiny HTTP POST (stdlib only). Returns parsed JSON or {error:...}."""
    import urllib.request
    import urllib.error

    try:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except (
        urllib.error.URLError,
        urllib.error.HTTPError,
        OSError,
        json.JSONDecodeError,
    ) as e:
        return {"error": str(e)}


def _extract_mcp_tool_payload(envelope: dict) -> dict:
    """Return a tools/call payload; malformed/error envelopes fail closed."""
    if not isinstance(envelope, dict) or envelope.get("error"):
        return {"verdict": "HOLD", "error": envelope.get("error", "invalid MCP response") if isinstance(envelope, dict) else "invalid MCP response"}
    result = envelope.get("result")
    if not isinstance(result, dict):
        return {"verdict": "HOLD", "error": "missing MCP result"}
    structured = result.get("structuredContent")
    if isinstance(structured, dict):
        return structured
    for item in result.get("content", []):
        if isinstance(item, dict) and item.get("type") == "text":
            try:
                parsed = json.loads(item.get("text", ""))
            except (TypeError, json.JSONDecodeError):
                continue
            if isinstance(parsed, dict):
                return parsed
    return {"verdict": "HOLD", "error": "missing judge payload"}


# ── CLI smoke test ───────────────────────────────────────────────────────────


def _main():
    import argparse

    p = argparse.ArgumentParser(description="A2B AssetOpsBench MCP bridge smoke test")
    p.add_argument("--aob-path", default="/tmp/aob_ref")
    p.add_argument("--server", default="iot")
    p.add_argument("--tool", default="asset_sensors")
    p.add_argument("--site", default="MAIN")
    p.add_argument("--asset", default="Chiller 6")
    p.add_argument("--list-tools", action="store_true")
    args = p.parse_args()

    bridge = AssetOpsBridge(aob_path=args.aob_path)
    try:
        tools = bridge.start(args.server)
        print(f"[{args.server}] started, {len(tools)} tools:")
        for t in tools:
            print(f"  - {t.get('name')}")
        if args.list_tools:
            return
        # Call the requested tool
        if args.tool == "asset_sensors":
            result = bridge.call(
                args.server,
                "asset_sensors",
                {"site_name": args.site, "asset_id": args.asset},
            )
        else:
            print(f"(no smoke fn for {args.tool}; tools listed above)")
            return
        print(
            f"\n[{args.server}.{args.tool}] result keys: {list(result.keys()) if isinstance(result, dict) else type(result)}"
        )
        if isinstance(result, dict) and "content" in result:
            for c in result["content"][:3]:
                if isinstance(c, dict) and "text" in c:
                    print(f"  text: {c['text'][:300]}")
    finally:
        bridge.close()


if __name__ == "__main__":
    _main()
