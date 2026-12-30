# Customer journey integration

The order-view module is a proposal for an authenticated response adapter. No URL is embedded and no production action is exposed. It does not prove settlement or replace server-side access checks. Keep the order simulator local. Never use it as a source of order state.

1. Obtain a versioned deployment contract and independently verify its origin, tenant and order lookup, network, token contract, payee, expiry, document binding and facilitator status. Map its fields to the reviewed display model. Reject unrecognized versions and mismatched sessions.
2. Read the original order after ambiguous settlement. Do not repeat an authorization when delivery fails. Only show the result and receipt for the matching customer and order. Never use the display state to recognize revenue.
3. Test the mapping against fresh isolated responses, then check the deployed implementation from a second client before enabling controls. Confirm that raw documents, signatures and receipt tokens never enter logs or URLs.
4. Run node market/test-order.mjs for display cases. Run python market/test_browser.py for the 20 localized previews. Review the new market/journeys.txt and market/locales.txt entries with native readers. Localized previews stay noindex until approval. The technical directory, longer articles and legacy archive remain English.
5. For each new service, verify the guide, request terms, eligibility, evidence, checkout, receipt, failure and recovery before changing its release status. The local demo must remain usable independently.
