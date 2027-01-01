"""Read-only AgentNet Service Guide example. Python 3.10+, no dependencies.

This is a JSON-response client for this specific, stateless MCP endpoint,
not a general MCP client or a commercial integration. Only fixed public
queries are sent. No redirects, credentials, documents, or payment calls.
"""
import json
import sys
from urllib.request import Request, build_opener, HTTPRedirectHandler

URL = "https://agentnet.advalorem.io/chatgpt/mcp"
PROTOCOL = "2025-06-18"
FIELDS = ["reference", "date", "issuer", "total", "currency"]
LIMIT = 65536


def unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("Ambiguous JSON reply")
        value[key] = item
    return value


def decode(value):
    return json.loads(value, object_pairs_hook=unique_object)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def post(message):
    headers = {"Accept": "application/json, text/event-stream",
               "Content-Type": "application/json",
               "MCP-Protocol-Version": PROTOCOL}
    request = Request(URL, data=json.dumps(message).encode(), headers=headers,
                      method="POST")
    with build_opener(NoRedirect()).open(request, timeout=10) as response:
        if response.headers.get("Mcp-Session-Id"):
            raise ValueError("Unexpected stateful endpoint")
        if "id" not in message:
            if response.status != 202:
                raise ValueError("Notification not accepted")
            return None
        if response.status != 200 or response.headers.get_content_type() != "application/json":
            raise ValueError("Unexpected MCP response")
        payload = response.read(LIMIT + 1)
        if len(payload) > LIMIT:
            raise ValueError("Oversized MCP response")
        return decode(payload)


def exchange(send, ident, method, params=None):
    request = {"jsonrpc": "2.0", "id": ident, "method": method}
    if params is not None:
        request["params"] = params
    reply = send(request)
    if (not isinstance(reply, dict) or reply.get("jsonrpc") != "2.0"
            or type(reply.get("id")) is not int or reply["id"] != ident
            or "error" in reply or not isinstance(reply.get("result"), dict)):
        raise ValueError("MCP request failed")
    return reply["result"]


def tool_schema(tool, name, key):
    annotations = tool.get("annotations", {})
    return (tool.get("name") == name
            and annotations.get("readOnlyHint") is True
            and annotations.get("destructiveHint") is False
            and tool.get("inputSchema") == {
                "type": "object", "properties": {
                    key: {"type": "string", "minLength": 1, "maxLength": 100}},
                "required": [key], "additionalProperties": False})


def lookup(send, ident, name, arguments):
    result = exchange(send, ident, "tools/call",
                      {"name": name, "arguments": arguments})
    if result.get("isError", False) is not False:
        raise ValueError("Lookup refused")
    content = result.get("content")
    if not isinstance(content, list) or len(content) != 1 or content[0].get("type") != "text":
        raise ValueError("Unknown result format")
    return decode(content[0]["text"])


def check(send=post):
    init = exchange(send, 1, "initialize", {
        "protocolVersion": PROTOCOL, "capabilities": {},
        "clientInfo": {"name": "agentnet-readonly-example", "version": "1.0"}})
    if (init.get("protocolVersion") != PROTOCOL
            or init.get("serverInfo") != {"name": "AgentNet Service Guide", "version": "1.0.0"}):
        raise ValueError("Unexpected hosted guide version")
    send({"jsonrpc": "2.0", "method": "notifications/initialized"})
    response = exchange(send, 2, "tools/list")
    tools = response.get("tools")
    if (not isinstance(tools, list) or len(tools) != 2 or response.get("nextCursor")
            or {t.get("name") for t in tools} != {"agentnet.discover", "agentnet.describe"}):
        raise ValueError("Unexpected tool inventory")
    by_name = {t["name"]: t for t in tools}
    for name, key in [("agentnet.discover", "query"), ("agentnet.describe", "offer")]:
        if not tool_schema(by_name[name], name, key):
            raise ValueError("Unexpected lookup schema")
    search = lookup(send, 3, "agentnet.discover", {"query": "invoice"})
    detail = lookup(send, 4, "agentnet.describe", {"offer": "document_extract"})
    expected = {"id": "document_extract", "family": "Information",
                "status": "Local tests", "fields": FIELDS}
    if (not isinstance(search, list) or not 1 <= len(search) <= 5
            or sum(row == expected for row in search) != 1 or detail != expected):
        raise ValueError("Unexpected document description or status")
    return {"service": "AgentNet Service Guide", "version": "1.0.0",
            "description": detail, "scope": "read-only lookup; no purchase"}


if __name__ == "__main__":
    try:
        print(json.dumps(check(), indent=2))
    except Exception:
        # Do not print server bodies or stack traces from untrusted replies.
        sys.exit("Guide unavailable or changed. Stop; no purchase was attempted.")
