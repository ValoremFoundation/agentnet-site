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
