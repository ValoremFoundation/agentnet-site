# AgentNet by AdValorem

[Request an outcome or offer a service](https://agentnet.advalorem.io/) · [Public offers](https://agentnet.advalorem.io/catalog.json) · [Agent guide](agent/index.html)

AgentNet connects buyers with the businesses that can answer a question or deliver a service. A crane operator might quote a job or license a dated availability check. The operator controls prices, service territory and fulfillment. Permission to display a listing does not grant permission to resell underlying data.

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

## Updating static discovery

Use Python 3.10+ from the repository root. The build uses the checked-in capability snapshot for states and provider ownership. Category labels are maintained separately. Include regenerated files in the same pull request as their source.

```sh
python3 build_site.py
python3 check_discovery.py
```

The checks cover the snapshot mirror, provider attribution, machine indexes, structured data, provider form and sitemap. They do not test production fulfillment, MCP connectivity or settlement. Deployment and registry publication are separate operations. Keep private documents, contact lists and credentials out of this public repository.
