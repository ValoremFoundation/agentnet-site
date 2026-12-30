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

## Checkout rehearsal and release handoff

Run `python explore/test_checkout.py` with Playwright Chromium. Choose a sample, review extraction and run the free demo. A separate result download contains detected values. Missing or conflicting labels remain null. The receipt omits document values and always has a DEMO identifier, zero charge and no settlement. Clear, edit or leave the page to discard in-memory results. Never import these downloads into production accounting.

### Integration with the commercial backend

Keep the rehearsal isolated. A browser demo ID is never a server order ID. Before connecting a separate production action, reconcile the following with Qwen's published API contract.

| Stage | Required behavior |
| --- | --- |
| Eligibility | Obtain explicit document upload permission. Reject unsupported input before payment. Never upload the sample automatically. |
| Price | Display a current challenge bound to this order, document and resource. Match exactly 10,000 atomic units on the approved six-decimal USDC asset. Show verified network, recipient, expiry and any separate fees before authorization. |
| Authorization | Require an explicit wallet approval, separate from review. Invalidate the challenge on edits, cancellation or expiry. Never store signing material in this UI. |
| Recovery | Use one stable request key for a purchase. If confirmation times out, recover status for that order before any retry. Never ask for a second payment to recover a settled order. |
| Delivery | Display server results, missing fields and a tenant-scoped receipt linked to the same order. Keep payment pending, settlement, delivery, refund and reconciliation distinct. |
| Independent release | Muse verifies the deployed build and negative cases with independent clients. Require actual production evidence before updating paid availability or earned revenue. |

Release inputs still required are the public API specification, allowed release origin, approved payment configuration and sanitized examples for challenge, pending, settled, delivered, refunded and expired orders. No endpoint or wallet values are inferred here.

## One-action review and free sourcing

The homepage, explorer header and document catalog entry open the demo checkout directly. The matching MCP proposal is ValoremFoundation/agentnet#3. The review has no payment authority. Run `python explore/test_sourcing.py` with Chromium to test the generated pages and form behavior.

The free RFQ is an editable draft generated locally. It never contacts a company. Supplier discovery contains two public references for Laredo, Texas, checked on 2026-12-29. See the [Suarez Bros. terminal listing](https://sbcrane.com/terminals/) and [HLI Laredo facility](https://www.hli.us.com/hli-laredo/). A facility listing does not establish mobile dispatch. Neither reference establishes inventory, consent, enrollment, territory, a commercial license or availability. Keep them out of payable search, assignment and outreach. Before replacing the sample directory, require source, expiry, permissions and confirmed capability filters from the runtime.

The storefront is a private preview with an unpublished JSON export. The existing intake link is separate. A public provider page requires an authenticated owner, rights review, publish authorization and readback. Never auto-import a browser draft as verified data.
