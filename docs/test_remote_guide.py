"""Offline checks of the runnable guide; never opens a socket."""
import json
import unittest
from remote_guide import check, decode, NoRedirect, PROTOCOL

DETAIL = {"id": "document_extract", "family": "Information",
          "status": "Local tests",
          "fields": ["reference", "date", "issuer", "total", "currency"]}


def tool(name, key):
    return {"name": name, "annotations": {"readOnlyHint": True, "destructiveHint": False},
            "inputSchema": {"type": "object", "properties": {
                key: {"type": "string", "minLength": 1, "maxLength": 100}},
                "required": [key], "additionalProperties": False}}


def text(value):
    return {"content": [{"type": "text", "text": json.dumps(value)}], "isError": False}


def fixtures():
    results = [
        {"protocolVersion": PROTOCOL, "serverInfo": {"name": "AgentNet Service Guide", "version": "1.0.0"}},
        None,
        {"tools": [tool("agentnet.discover", "query"), tool("agentnet.describe", "offer")]},
        text([DETAIL]), text(DETAIL)]
    return [None if result is None else {"jsonrpc": "2.0", "id": i if i == 1 else i-1,
                                         "result": result}
            for i, result in enumerate(results, 1)]


class GuideTests(unittest.TestCase):
    def run_fixture(self, responses):
        calls = []
        def send(message):
            calls.append(message)
            return next(responses)
        return check(send), calls

    def test_read_only_sequence(self):
        result, calls = self.run_fixture(iter(fixtures()))
        self.assertEqual(result["description"], DETAIL)
        self.assertEqual([x["method"] for x in calls],
                         ["initialize", "notifications/initialized", "tools/list", "tools/call", "tools/call"])
        self.assertEqual(calls[3]["params"], {"name": "agentnet.discover", "arguments": {"query": "invoice"}})
        self.assertEqual(calls[4]["params"], {"name": "agentnet.describe", "arguments": {"offer": "document_extract"}})

    def test_changed_inventory_stops_before_tool_call(self):
        responses = fixtures()[:3]
        responses[2]["result"]["tools"].append(tool("agentnet.checkout", "offer"))
        with self.assertRaisesRegex(ValueError, "inventory"):
            self.run_fixture(iter(responses))

    def test_schema_change_stops_before_tool_call(self):
        responses = fixtures()[:3]
        responses[2]["result"]["tools"][0]["inputSchema"]["additionalProperties"] = True
        with self.assertRaisesRegex(ValueError, "schema"):
            self.run_fixture(iter(responses))

    def test_changed_server_stops(self):
        responses = fixtures()[:1]
        responses[0]["result"]["serverInfo"]["version"] = "2.0.0"
        with self.assertRaisesRegex(ValueError, "version"):
            self.run_fixture(iter(responses))

    def test_rpc_id_mismatch(self):
        responses = fixtures()[:1]
        responses[0]["id"] = True
        with self.assertRaisesRegex(ValueError, "MCP request"):
            self.run_fixture(iter(responses))

    def test_status_change_stops(self):
        responses = fixtures()
        detail = dict(DETAIL, status="Live paid")
        responses[4]["result"] = text(detail)
        with self.assertRaisesRegex(ValueError, "description or status"):
            self.run_fixture(iter(responses))

    def test_error_is_not_an_empty_result(self):
        responses = fixtures()[:4]
        responses[3]["result"]["isError"] = True
        with self.assertRaisesRegex(ValueError, "refused"):
            self.run_fixture(iter(responses))

    def test_duplicate_keys(self):
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            decode('{"status":"Live paid","status":"Local tests"}')
        responses = fixtures()
        responses[4]["result"]["content"][0]["text"] = '{"id":"other","id":"document_extract"}'
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            self.run_fixture(iter(responses))

    def test_no_redirect(self):
        self.assertIsNone(NoRedirect().redirect_request(None, None, 307, "", {}, "https://example.invalid"))


if __name__ == "__main__":
    unittest.main()
