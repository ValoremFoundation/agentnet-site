# Local studio operation boundary — January 2, 2027
The existing 12 discovery/draft-read and 15 subsite operations have a
working isolated local adapter in studio.js. The catalog is not changed:
all 298 IDs remain discoverable with their original availability metadata.
No remote provider data or production publication is implied by a preview.

Run:
```sh
node market/test-studio.cjs
node market/test-studio-integration.cjs
python market/test_studio.py
```
The tests cover all 27 operation IDs, canonical site projection parity,
invalid input, draft isolation, immutable results, limits, and preconditions.
No checkout or external publication through this adapter. Site runtime and
provider state are not wired to a canonical authenticated API in this change.

Qwen: expose only verified read-only public capabilities and scoped
authenticated provider workflows, with canonical schemas, tenant isolation,
persistence, rights checks and real route tests. Do not promote the local
draft adapter as provider production functionality. Muse: verify deployed
version and permissions independently. Safe waves are independent of first
external paid receipt. Existing payment and data disclosure gates remain.
