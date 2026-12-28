"""Read-only MCP stdio server for AgentNet pilot requests. No network or disk writes."""
import json
import sys
from pathlib import Path

DATA = json.loads(Path(__file__).with_name("offers.json").read_text(encoding="utf-8"))
OFFERS = {row["id"]: row for row in DATA["offers"]}
VERSION = "2025-06-18"
FIELDS = {
    "offer": {"type": "string", "enum": list(OFFERS)},
    "need": {"type": "string", "minLength": 1, "maxLength": 500},
    "location": {"type": "string", "minLength": 1, "maxLength": 120},
    "deadline": {"type": "string", "minLength": 1, "maxLength": 120},
}
TOOLS = [
    {"name": name, "description": desc,
     "inputSchema": {"type": "object", "properties": props,
                     "required": list(props), "additionalProperties": False},
     "annotations": {"readOnlyHint": True, "openWorldHint": False}}
    for name, desc, props in [
        ("list_pilots", "List proposed USD service fees and terms. No checkout.", {}),
        ("prepare_request", "Draft a private buyer request locally. Never submits or pays. Use non-sensitive details.", FIELDS),
    ]
]


def call(name, args):
    if name == "list_pilots" and args == {}:
        return DATA
    if name != "prepare_request" or not isinstance(args, dict) or args.keys() != FIELDS.keys():
        raise ValueError
    for field, value in args.items():
        if not isinstance(value, str) or not value.strip() or len(value) > FIELDS[field].get("maxLength", 64):
            raise ValueError
    row = OFFERS.get(args["offer"])
    if row is None:
        raise ValueError
    draft = (f"Pilot {row['id']} — {row['title']}\nNeed: {args['need']}\n"
             f"Area: {args['location']}\nReply by: {args['deadline']}\n"
             f"Acceptance: {row['acceptance']}\nPlease confirm the fee and delivery date before starting.")
    return {"draft": draft, "proposed_usd_cents": row["usd_cents"],
            "manual_intake": DATA["buyer_url"], "submitted": False, "paid": False}


def respond(msg):
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}
    if "id" not in msg:
        return
    reply = {"jsonrpc": "2.0", "id": msg["id"]}
    method, params = msg["method"], msg.get("params", {})
    if method == "initialize":
        result = {"protocolVersion": VERSION, "capabilities": {"tools": {}},
                  "serverInfo": {"name": "agentnet-pilots", "version": DATA["version"]}}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        try:
            data = call(params["name"], params.get("arguments", {}))
        except (ValueError, KeyError, TypeError, AttributeError):
            return {**reply, "error": {"code": -32602, "message": "Invalid tool or arguments"}}
        result = {"content": [{"type": "text", "text": json.dumps(data)}]}
    else:
        return {**reply, "error": {"code": -32601, "message": "Method not found"}}
    return {**reply, "result": result}


if __name__ == "__main__":
    for line in sys.stdin:
        try:
            response = respond(json.loads(line))
        except json.JSONDecodeError:
            response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        if response is not None:
            print(json.dumps(response), flush=True)
