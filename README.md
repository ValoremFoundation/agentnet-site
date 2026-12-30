# AgentNet by AdValorem

[Request an outcome or offer a service](https://agentnet.advalorem.io/) · [Public offers](https://agentnet.advalorem.io/catalog.json) · [Agent guide](agent/index.html)

AgentNet connects buyers with the businesses that can answer a question or deliver a service. A crane operator might quote a job or license a dated availability check. The operator controls prices, service territory and fulfillment. Permission to display a listing does not grant permission to resell underlying data.

## Request a sourcing pilot

[Request a pilot](https://agentnet.advalorem.io/?create=buyer) by including its ID, location, deadline and a short description. [Suppliers can offer a capability here](https://agentnet.advalorem.io/?create=provider).

| Pilot ID | Proposed fee per report | What you receive |
| --- | ---: | --- |
| `supplier-shortlist` | $29 | Three local suppliers with dated sources, contact routes and evidence of fit |
| `rfq-brief` | $9 | One supplier-ready quote request with missing details flagged |
| `quote-comparison` | $49 | A side-by-side comparison of two or three quotes for one job |

These are requests for review. Confirm the fee and delivery date before work begins. No supplier availability, reservation or payment is implied. Omit sensitive documents from the initial request.

[Machine-readable pilot terms](pilots/offers.json) · [Local MCP setup](pilots/README.md)

## Start with a specific request

**Buyers** can [describe an outcome](https://agentnet.advalorem.io/) in plain language. Include the location, quantity, deadline and what would count as a useful answer. For example, “Find an operator serving Laredo who can quote a two-day crane rental next week. Include mobilization, operator costs and quote expiry.”

**Providers** can [describe a capability](https://agentnet.advalorem.io/) even without an API. Include your service area, lead time, what you can confirm and how you price it. Separate details you can publish from information you will share privately. Keep customer records and confidential documents out of public submissions and GitHub issues.

**Agent developers** can start with the read-only inventory check below. An empty list means the snapshot contains zero published offers. A request, a supplier quote and a confirmed booking are separate steps. Treat MCP scopes and x402 settlement as unverified until demonstrated for the specific integration.

## Which inventory should a client use?

| Source | Meaning |
| --- | --- |
| [Marketplace discovery](https://agentnet.advalorem.io/llms.txt) and [public offers](https://agentnet.advalorem.io/catalog.json) | Current public marketplace surfaces. Check freshness, eligibility and terms before requesting a quote. |
| [Repository snapshot](agentnet-catalog.json) and its [.well-known mirror](.well-known/agentnet-catalog.json) | Historical capability records. Check `reconciled_at`. GREEN does not prove a live endpoint, provider authorization or an available offer. |
| [Static short index](llms.txt) and [extended index](llms-full.txt) | Generated references for the historical site at agentic.advalorem.io. |
| MCP tool list | Operations exposed by a particular authenticated server. Tool counts are independent of offer counts. |

Read the public offer count without invoking a tool or making a payment.

```sh
curl --fail --silent --show-error --max-time 10 https://agentnet.advalorem.io/catalog.json | python3 -c '
import json,sys
d=json.load(sys.stdin)
if not isinstance(d["offers"],list) or type(d["offer_count"]) is not int or d["offer_count"]!=len(d["offers"]):
    raise ValueError("Invalid offer inventory")
print(d["offer_count"])
'
```

An empty list is a valid snapshot. If lookup fails, report unknown availability. Never route payment from archived recipients or prices. An equipment request needs a supplier response with scope, expiry, exclusions and price before a buyer can accept it.

## Check the marketplace routes

Run `python3 discovery.py` for offline examples or `python3 discovery.py --live` for a read-only check of both hosts. The live check expects the legacy host to redirect each path to AgentNet, matching public offer counts in JSON and text, HTML at `/app` and access control at `/roadmap`. It reports routing problems separately from the static build. These checks do not submit requests, sign in or spend funds.

## Updating static discovery

Use Python 3.10+ from the repository root. The build uses the checked-in capability snapshot for states and provider ownership. Category labels are maintained separately. Include regenerated files in the same pull request as their source.

```sh
python3 build_site.py
python3 check_discovery.py
python3 check_links.py
python3 discovery.py
```

The checks cover the snapshot mirror, provider attribution, machine indexes, structured data, provider form and sitemap. They do not test production fulfillment, MCP connectivity or settlement. Deployment and registry publication are separate operations. Keep private documents, contact lists and credentials out of this public repository.

## Documentation and MCP discovery

[Open the guide](docs/index.html) or serve this repository locally and visit `/docs/`. It includes human and agent walkthroughs, the searchable roadmap, client setup, eight local MCP tools and x402 review boundaries. Rebuild with `python3 build_site.py` and run `python3 check_discovery.py`. The guide uses the same rows as the market inspector. Keep `docs/server.json` identical to the [connector metadata](https://github.com/ValoremFoundation/agentnet-mcp/blob/main/server.json).

Include `docs/`, `directories/`, `explore/catalog.js` and the hidden `.well-known/ai-catalog.json` in the static release. Check the public content of each file before submitting to PulseMCP or validating a badge. A fallback homepage with status 200 is a failed check.
