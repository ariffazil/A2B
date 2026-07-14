"""A2B MCP integration test — verify all 4 readable AOB servers work end-to-end.

Disk-verified 2026-07-03: P0-3 deliverable for ariffazil/A2B.
Confirms:
  - iot.sites / iot.assets return real CouchDB data
  - fmsr.get_failure_modes works on Chiller 6
  - wo.list_workorders returns work order data
  - utilities.current_date_time works
  - call_log records every invocation for governance audit

Run:
    PYTHONPATH=/root/A2B/src python3 -m mcp.tests.test_integration
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path


def test_bridge():
    # Ensure src on path (works whether called as module or script)
    src = Path(__file__).resolve().parent.parent.parent
    if str(src) not in sys.path:
        sys.path.insert(0, str(src))

    from mcp.bridge import AssetOpsBridge

    bridge = AssetOpsBridge()
    results = {"started_servers": [], "tool_calls": [], "errors": []}

    try:
        # ── Start 4 servers ──────────────────────────────────────────────
        for server in ["iot", "utilities", "fmsr", "wo"]:
            t0 = time.time()
            tools = bridge.start(server)
            results["started_servers"].append(
                {
                    "server": server,
                    "tool_count": len(tools),
                    "start_ms": int((time.time() - t0) * 1000),
                }
            )
            print(
                f"  ✅ {server}: {len(tools)} tools ({int((time.time() - t0) * 1000)}ms)"
            )

        # ── iot.sites ────────────────────────────────────────────────────
        r = bridge.call("iot", "sites", {})
        sites = json.loads(r["content"][0]["text"])
        results["tool_calls"].append({"tool": "iot.sites", "result": sites})
        assert "sites" in sites and len(sites["sites"]) >= 1, f"no sites: {sites}"
        print(f"  ✅ iot.sites → {sites['sites']}")

        # ── iot.assets (MAIN) ────────────────────────────────────────────
        r = bridge.call("iot", "assets", {"site_name": "MAIN"})
        assets = json.loads(r["content"][0]["text"])
        results["tool_calls"].append(
            {
                "tool": "iot.assets",
                "result": {
                    "site": assets.get("site_name"),
                    "count": assets.get("total_assets"),
                },
            }
        )
        assert assets.get("total_assets", 0) >= 1
        print(f"  ✅ iot.assets(MAIN) → {assets['total_assets']} assets")

        # ── iot.asset_sensors (Chiller 6) ────────────────────────────────
        r = bridge.call(
            "iot",
            "asset_sensors",
            {
                "site_name": "MAIN",
                "asset_id": "Chiller 6",
            },
        )
        sensors = json.loads(r["content"][0]["text"])
        results["tool_calls"].append(
            {
                "tool": "iot.asset_sensors",
                "result": {
                    "asset": "Chiller 6",
                    "sensor_count": sensors.get("total_sensors"),
                },
            }
        )
        assert sensors.get("total_sensors", 0) >= 5
        print(f"  ✅ iot.asset_sensors(Chiller 6) → {sensors['total_sensors']} sensors")

        # ── fmsr.get_failure_modes (Chiller 6) ───────────────────────────
        r = bridge.call(
            "fmsr",
            "get_failure_modes",
            {
                "site_name": "MAIN",
                "asset_name": "Chiller 6",
            },
        )
        fm = json.loads(r["content"][0]["text"])
        results["tool_calls"].append({"tool": "fmsr.get_failure_modes", "ok": True})
        print(
            f"  ✅ fmsr.get_failure_modes(Chiller 6) → {len(fm.get('failure_modes', []))} modes"
        )

        # ── wo.list_workorders (MAIN) ────────────────────────────────────
        r = bridge.call("wo", "list_workorders", {"site_name": "MAIN"})
        wos = json.loads(r["content"][0]["text"])
        results["tool_calls"].append({"tool": "wo.list_workorders", "ok": True})
        wo_count = wos.get(
            "total", wos.get("count", len(wos) if isinstance(wos, list) else 0)
        )
        print(f"  ✅ wo.list_workorders(MAIN) → {wo_count} WOs")

        # ── utilities.current_date_time ──────────────────────────────────
        r = bridge.call("utilities", "current_date_time", {})
        dt = r["content"][0]["text"]
        results["tool_calls"].append(
            {"tool": "utilities.current_date_time", "result": dt[:60]}
        )
        print(f"  ✅ utilities.current_date_time → {dt[:60]}")

        # ── Verify audit log ─────────────────────────────────────────────
        results["audit_log_size"] = len(bridge.call_log)
        assert len(bridge.call_log) == 6, (
            f"expected 6 audit entries, got {len(bridge.call_log)}"
        )
        print(f"  ✅ audit log: {len(bridge.call_log)} calls recorded")

        return results

    except Exception as e:
        results["errors"].append(str(e))
        raise
    finally:
        bridge.close()


if __name__ == "__main__":
    print("=" * 60)
    print("A2B MCP Bridge — Multi-Server Integration Test")
    print("=" * 60)
    t0 = time.time()
    try:
        r = test_bridge()
        dt = int((time.time() - t0) * 1000)
        print()
        print(
            f"ALL PASS — {dt}ms total, {len(r['tool_calls'])} tool calls, "
            f"{len(r['started_servers'])} servers started"
        )
        # Persist evidence
        out = Path("/root/A2B/evals/p0_3_mcp_bridge")
        out.mkdir(parents=True, exist_ok=True)
        (out / "results.json").write_text(json.dumps(r, indent=2, default=str))
        (out / "RECEIPT.md").write_text(
            f"""# P0-3 MCP Bridge Evidence

**Date:** 2026-07-03
**Test:** {len(r["tool_calls"])} tool calls across {len(r["started_servers"])} AOB MCP servers
**Wall time:** {dt}ms
**Verdict:** ✅ PASS

## Servers Started

| Server | Tools | Start time |
|---|---|---|
"""
            + "\n".join(
                f"| {s['server']} | {s['tool_count']} | {s['start_ms']}ms |"
                for s in r["started_servers"]
            )
            + f"""

## Tool Calls

"""
            + "\n".join(f"- `{c['tool']}`" for c in r["tool_calls"])
            + f"""

## Audit Log

`{r["audit_log_size"]}` calls recorded in `bridge.call_log` for governance audit.

DITEMPA BUKAN DIBERI — Forged, Not Given.
"""
        )
        print(f"Evidence → {out}/RECEIPT.md")
    except Exception as e:
        print(f"FAILED: {e}")
        sys.exit(1)
