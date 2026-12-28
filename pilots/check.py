"""Exercise a separate MCP process over stdio with synthetic requests."""
import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
archive = json.loads((root.parent / "agentnet-catalog.json").read_text(encoding="utf-8"))
ids = {row["capability_id"] for row in archive["capabilities"]}
msgs = []


def send(method, **params):
    msgs.append(dict(jsonrpc="2.0", id=len(msgs), method=method, params=params))


send("initialize", protocolVersion="2025-06-18", capabilities={}, clientInfo={"name": "test", "version": "1"})
send("notifications/initialized")
del msgs[-1]["id"]
send("tools/list")
send("tools/call", name="list_pilots")
prices = {"rfq-brief": 900, "supplier-shortlist": 2900, "quote-comparison": 4900}
for offer in prices:
    args = dict(offer=offer, need="Crane rental", location="Laredo", deadline="Friday")
    send("tools/call", name="prepare_request", arguments=args)
for changes in ({"offer": "unknown"}, {"need": " "}, {"pay": True}, {"location": "x"*121}):
    send("tools/call", name="prepare_request", arguments={**args, **changes})
send("tools/call", name="pay")
out = subprocess.run([sys.executable, str(root / "server.py")], check=True, timeout=10,
                     input="".join(json.dumps(m)+"\n" for m in msgs), text=True, capture_output=True)
rows = [json.loads(line) for line in out.stdout.splitlines()]
assert [r["id"] for r in rows] == [m["id"] for m in msgs if "id" in m]
assert rows[0]["result"]["protocolVersion"] == "2025-06-18"
assert [t["name"] for t in rows[1]["result"]["tools"]] == ["list_pilots", "prepare_request"]
data = json.loads(rows[2]["result"]["content"][0]["text"])
assert data["status"] == "request_only" and data["x402"] == {"enabled": False, "accepts": []}
assert len(data["offers"]) == 3
for row, reply in zip(data["offers"], rows[3:6]):
    assert set(row["historical_candidates"]) <= ids
    result = json.loads(reply["result"]["content"][0]["text"])
    assert row["usd_cents"] == prices[row["id"]] == result["proposed_usd_cents"]
    assert row["id"] in result["draft"] and "Laredo" in result["draft"]
    assert not result["paid"] and not result["submitted"]
assert all(r["error"]["code"] == -32602 for r in rows[6:])
print("MCP stdio: 2 tools, 3 priced drafts, 5 invalid operations rejected")
