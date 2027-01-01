# Check the document preview before release

A buyer should see a proposed **0.01 USDC** price and **0.00 USDC due**. The public example accepts an offer ID only. Never put documents, signatures or wallet details in the sample.

## Compare the two builds

Use a trusted local copy of the [AgentNet example linked from the playground](https://github.com/ValoremFoundation/agentnet/tree/cb8fe4699392079bb3cb6cdd1e8e0277dc014f75) next to this repository. From the site repository root, use Python 3.12 and replace the sibling path if needed.

```sh
python3 first-cent/test_pair.py
python3 first-cent/check_pair.py ../agentnet
python3 first-cent/check_routes.py
```

In Windows PowerShell use `py -3.12` in place of `python3`. Inspect the companion repository before running the comparison. It executes that checkout's local Python client and stdio server. No network or wallet is needed.

The comparison checks the built page's download and visible request against the fixed read-only sequence, then compares the recorded response with the replay, direct client and discovery in six languages. A mismatch needs investigation. Do not regenerate the snapshot just to make it pass. Record both commit IDs with the results.

## Verify routing separately

After an authorized preview deployment, run `python3 first-cent/check_routes.py --public` from the matching site revision. This reads the public pages and required scripts. Exit 1 means a mismatch. Exit 2 means evidence was unavailable. The offline and public checks do not execute JavaScript.

Open the [landing page](https://agentic.advalorem.io/first-cent/) and choose **Review checkout**. Compare the [browser link](https://agentic.advalorem.io/explore/en/index.html#checkout) with the [MCP destination](https://agentic.advalorem.io/explore/en/#checkout). Both must show the same free review. A homepage ending in `/#checkout` fails even if it loads successfully. Keep the page paths and relative script paths intact across hostname changes.

These checks cover the preview only. A paid release needs separate evidence of authorization, external settlement, delivery, a retrievable receipt and reconciled revenue for the same order.

## Release handoff for Qwen and Muse

Record the site and flagship commit IDs from the **Compare site with flagship MCP** job. It runs on pull requests and after merge to main. Review any differences before deployment. A green result covers the local preview contract only.

From a clean checkout of the release candidate run `python first-cent/check_release.py --full` for offline coverage. This includes the market guides, translated forms, explorer locales, static checkout and associated scripts. Local mode uses files for both hostnames.

After the site owner reports deployment, run `python first-cent/check_routes.py --public` and then `python first-cent/check_release.py --public` for a small public sample. Add `--full` to the second command for all release comparisons. The public checks issue HTTPS GETs only. Compare against the exact deployed revision. Record both the expected and returned hashes and inspect content differences such as CDN transformations. A generic app shell, dropped path or unexpected redirect is a failure. Exit 2 means unavailable evidence when no mismatch is confirmed.

For acceptance, open the deployed guide in English and a right-to-left locale. Check question deep links, locale switching, the document preview and the return to review. Verify the deployed build independently of GitHub. Keep the local preview separate from any later authorized checkout. Never publish customer inputs, payment proofs or secrets to this repository.

## Runtime discovery and checkout links

Keep the runtime routes for /catalog.json and /llms.txt ahead of the static
file handler on EC2. The public offer count can change without a site build.
Run `python discovery.py --live` from the site root and compare the two
counts on the same deployment. A zero count can pass consistency checks
even when no purchase is available. Check the actual document_extract
offer against the signed-off runtime terms before enabling checkout.

The release comparison checks both historical registry copies and both
links below through each hostname. Preserve each query through redirects.

- /market/operation.html?id=document_extract
- /market/playground.html?offer=document_extract

The 105-record archive cannot authorize a payment. Use the verified
runtime challenge for payment terms. Keep review free. For production
acceptance, record the deployed revisions, order ID, settlement, delivered
JSON, retrievable receipt and ledger reconciliation in restricted evidence.

### Inspect the first listing before testing payment

Run `python discovery.py --live --first-cent` from the site root. This
adds a product check to the existing read-only discovery checks. It sends
no documents or payment requests. The public summary can use either
“1 published public offer” or the plural form.

The command looks for the exact document_extract identifier in id,
operation, operation_id, product_id or offer_id. An empty catalog, an
unrecognized identifier, multiple candidates or a listing explicitly
marked unavailable requires review. A listing can coexist with a routing
error. Read both the listing and errors fields. A zero exit confirms
discovery only.

For a listed offer, the first-cent check also compares the catalog price
with the linked document entry in `llms.txt`. It expects integer
`price_micros` of 10000, currency `USDC`, billing unit `per_request`,
price policy `paid` and a single matching link ending in `$0.01 /request`.
A price mismatch keeps `listing` at `listed` and adds a specific error.
Check the error list even when the offer is visible. If the text feed
cannot be read, its price is unknown.

Before a purchase, independently verify the actual challenge, asset,
recipient, network, fees, expiry and authorization. A listing cannot
establish settlement, delivery, a retrievable receipt or reconciliation.

## AN-0001 preview and recovery handoff

The local preview applies the proposed overlap limits from the registry
acceptance cases before Unicode normalization. A single document must fit
20,000 Unicode code points and 32,768 UTF-8 bytes. Batch review retains
its aggregate byte limit and checks each document separately. This does
not configure production limits. Changing the input clears previous
demo results and zero-charge receipts. No draft recovery store is created.

Run `node explore/test_market.mjs` and `python explore/test_checkout.py`
with Playwright Chromium installed for the latter. Use `python first-cent/test_pair.py`
for offline preview and recovery controls.

Qwen can compare a **local** V10.9 projection of observed synthetic events
using `python first-cent/check_recovery.py PATH_TO_SANITIZED_JSONL`.
Use only the fixed aliases from the synthetic protocol. Preserve event order
and repeated events. Do not fill gaps, substitute fixtures or commit traces.
Exit 0 means the projection matches, 1 means a mismatch and 2 means an
input or usage error. The matching digest identifies the supplied bytes only.

Muse should independently check the same runtime revision against the two
synthetic orders, including persisted state after restart, one settlement per
order, interrupted delivery, retrieval of the original receipt and ledger
reconciliation. Record the runtime, site and registry SHAs alongside the
sanitized findings. A matching trace alone cannot establish provenance,
durability or buyer authorization. Keep payment unavailable until deployed
terms and independent evidence agree.
