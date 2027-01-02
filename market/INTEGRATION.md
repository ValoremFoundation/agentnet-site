# Customer journey integration

The order-view module is a proposal for an authenticated response adapter. No URL is embedded and no production action is exposed. It does not prove settlement or replace server-side access checks. Keep the order simulator local. Never use it as a source of order state.

1. Obtain a versioned deployment contract and independently verify its origin, tenant and order lookup, network, token contract, payee, expiry, document binding and facilitator status. Map its fields to the reviewed display model. Reject unrecognized versions and mismatched sessions.
2. Read the original order after ambiguous settlement. Do not repeat an authorization when delivery fails. Only show the result and receipt for the matching customer and order. Never use the display state to recognize revenue.
3. Test the mapping against fresh isolated responses, then check the deployed implementation from a second client before enabling controls. Confirm that raw documents, signatures and receipt tokens never enter logs or URLs.
4. Run node market/test-order.mjs for display cases. Run python market/test_browser.py for the 20 localized previews. Review the new market/journeys.txt and market/locales.txt entries with native readers. Localized previews stay noindex until approval. The technical directory, longer articles and legacy archive remain English.
5. For each new service, verify the guide, request terms, eligibility, evidence, checkout, receipt, failure and recovery before changing its release status. The local demo must remain usable independently.

## Verify the deployed release

From the exact site checkout run `python first-cent/check_release.py` for local comparison and redirect failure fixtures. After the authorized deployment, run `python first-cent/check_release.py --public` from an independent client. It reads 20 public paths on each hostname with bounded HTTPS GETs. Record both commit SHAs and the resulting JSON privately. Exit 1 indicates a difference to investigate, including server-side transformations. Exit 2 indicates unavailable evidence without a confirmed mismatch. The check cannot prove a payment or verify a browser session.

For the separate checkout test, also run `python first-cent/check_routes.py --public`. Confirm the desired hostname, redirect behavior and language URLs in a browser before changing any canonical URL. Keep the local review and public execution checks separate.

## V12.0 handoff boundary (2027-01-01)

Source: [Qwen's sanitized draft handoff](https://github.com/ValoremFoundation/agentnet/blob/6c54cd3f0e0769f6f9e16d42fd3e8c01d83a2853/docs/handoffs/qwen-v12-0.json), [runtime PR #15](https://github.com/ValoremFoundation/agentnet/pull/15). The source states that settlement is synthetic, production is unverified and checkout is disabled. This is a mapping proposal, not a production adapter or approval of the draft.

| Runtime evidence | Buyer display (only after verified buyer-side mapping) |
| --- | --- |
| `created` | Review only; no payment implied. |
| `authorized` | Pending settlement; read the original order, never authorize a second time on ambiguity. |
| `settled` | Waiting for extraction; settlement must be independently proven, not inferred from a status string. |
| `execution_provider_failed`, `execution_quality_failed`, `execution_blocked` | Interrupted only if the same authorized order is confirmed settled; otherwise hold for verification. |
| `delivery_replayed` | Recover original delivery and receipt; never initiate another purchase. |
| `ready_to_reexecute` | Existing settled order may be eligible for recovery; wait for the verified server contract to allow execution. |
| `NO_DELIVERY_TO_RECOVER`, `EXECUTION_IN_FLIGHT_AMBIGUOUS` | Hold and check status; no new authorization, no blind retry. |
| `delivered` or execution `completed` | Show result and receipt only with matching order, independently authenticated tenant, authorization, settlement, delivery output and receipt references. |
| `refundEligible` | Eligibility signal only, not a refund or a confirmed dispute endpoint. |

The V12.0 routes are operator-only with session-derived tenants. Do not call them from the public browser or distribute operator credentials. The fixture offer's 10000 atomic, six-decimal USDC and catalog-pinned Base network are not verified public payment instructions. Do not embed them as live terms. The receipt fixture and its integer equality reconciliation rule are useful for offline tests, not proof of a real transaction. The existing read-only display model intentionally rejects raw operator records, receipts and offer fixtures. Keep the simulator and preview distinct.

**Release gate:** Qwen must provide a buyer-safe, versioned contract with authenticated ownership, exact deployed revision, actual asset contract, recipient, fees, expiry, document binding, private preview and supported payment/recovery/receipt routes. Muse must independently certify that same revision, including authorization, single settlement, delivery, receipt retrieval, interrupted and duplicate recovery, and reconciliation. Missing or inconsistent evidence keeps checkout disabled. Only then map and test the buyer-facing response; never use the draft operator shape as the browser API.
