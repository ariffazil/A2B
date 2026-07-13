import json

from src.mcp.bridge import _extract_mcp_tool_payload


def test_extracts_judge_payload_from_text_content():
    envelope = {"result": {"content": [{"type": "text", "text": json.dumps({"verdict": "SEAL"})}]}}
    assert _extract_mcp_tool_payload(envelope)["verdict"] == "SEAL"


def test_transport_error_fails_closed():
    result = _extract_mcp_tool_payload({"error": "connection refused"})
    assert result["verdict"] == "HOLD"


def test_malformed_envelope_fails_closed():
    assert _extract_mcp_tool_payload({"result": {"content": []}})["verdict"] == "HOLD"
