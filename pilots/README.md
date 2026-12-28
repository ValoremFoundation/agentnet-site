# AgentNet sourcing pilots

[Review proposed prices and acceptance criteria](offers.json) or [request a pilot](https://agentnet.advalorem.io/?create=buyer). These are proposed AgentNet reports. Historical capability IDs indicate possible implementation options only. No third-party endorsement or delivery commitment is implied.

## Connect a local agent

From a checkout of this repository, run `python3 pilots/check.py` with Python 3.10 or newer. The test starts a separate process and uses synthetic data. On Windows use `py -3.12 pilots/check.py`.

For a client with MCP stdio support, configure a server with the absolute paths for your system. This example uses a Python executable available on PATH.

```json
{
  "mcpServers": {
    "agentnet-pilots": {
      "command": "python3",
      "args": ["/absolute/path/to/agentnet-site/pilots/server.py"]
    }
  }
}
```

The server supports MCP 2025-06-18. Call `list_pilots` with `{}` to see terms. Call `prepare_request` with the following example arguments.

```json
{
  "offer": "supplier-shortlist",
  "need": "Find three crane rental operators serving the job site. Include public evidence of service territory.",
  "location": "Laredo, Texas",
  "deadline": "Friday at noon Central time"
}
```

Review the draft and paste it into the buyer form. The server runs locally without network access or credentials. It cannot submit, reserve, or collect funds.

## Payment status

The public [sandbox manifest](https://agentnet.advalorem.io/join/agentnet.json) describes a separate demo. A sandbox HTTP 402 response with no accepted payment methods cannot settle an order. Never send funds to an address from archived capability data. Only use a future paid route after verifying its production offer, terms, asset, network, amount, payee and receipt handling.
