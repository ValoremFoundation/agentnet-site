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
