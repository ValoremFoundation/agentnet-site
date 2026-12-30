# Guided discovery

Run `python explore/build.py ../agentnet` from the site checkout with a reviewed flagship sibling. The generator validates both pilot files before generating six static pages and a compact catalog snapshot. Review the generated diff whenever prices, IDs, statuses or scope change. Translate and review scope changes before release. Run `python explore/test_ui.py` with Playwright and Chromium installed. CHROMIUM may point to a browser executable.

## Release order

1. Review alongside [MCP changes](https://github.com/ValoremFoundation/agentnet/pull/1). Check all locale URLs and the agentic host canonical against EC2 redirects. If production uses agentnet, change the generator base and sitemap together before publication. Verify language glyphs and translation quality.
2. Verify the buyer and provider links and form acceptance on staging. The private browser draft requires manual transfer. No data is submitted automatically. Confirm the site generator preserves the navigation and sitemap on rebuild.
3. Connect the approved intake API with explicit submission, a durable request ID and a receipt. Add document eligibility as the next starter only after independent acceptance. Keep x402 purchasing separate until the external settlement and recovery checks pass.
4. In the release pipeline rebuild against a pinned catalog, check for drift, and compare deployed HTML, MCP and catalog terms. Add reviewed locales progressively. Keep English technical identifiers stable.

## Free document checker

Use the flagship branch containing catalog/document-review.json. Run python explore/test_checker.py alongside test_ui.py. The default panel processes pasted or UTF-8 .txt data locally (32 KiB maximum). Use one Field: value per line and YYYY-MM-DD dates. This is a small format checker. It does not authenticate documents, check arithmetic or guarantee extraction. Its JSON field report contains only flags, never the original values. Keep this page free of session replay, input tracking and third-party scripts.

The proposed JSON extraction price is read from the reviewed contract. No upload, wallet request or purchase is implemented. Before enabling a separate commercial flow, obtain the approved API schema, release fingerprint, free eligibility response, bound price challenge, explicit authorization UI, receipt and recovery contract. Reject changed price or recipient, stale responses and duplicate submissions. Independent testing is required before describing it as available.
