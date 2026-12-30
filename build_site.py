#!/usr/bin/env python3
"""Build the consolidated agentic.advalorem.io static site.
Single site: agentic + capabilities + categories + providers (+ new provider
onboarding) + research + AI-agent surfaces (llms.txt, catalog, agent/ guide,
robots, sitemap, JSON-LD). No builder.advalorem.io / mev.advalorem.io links.
"""
import json, os, re, datetime, html
from collections import defaultdict
ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://agentic.advalorem.io"
DATA = json.load(open(os.path.join(ROOT, "build_data.json")))
CATS_DETAIL = json.load(open(os.path.join(ROOT, "cats_detail.json")))
from collections import Counter

CATEGORIES = DATA["categories"]
CATALOG = json.load(open(os.path.join(ROOT, "agentnet-catalog.json")))
MARKET = "https://agentnet.advalorem.io"
ROWS = CATALOG["capabilities"]
GEN_TS = CATALOG["reconciled_at"]
GEN_HUMAN = GEN_TS[:10]
if len(ROWS) != CATALOG["record_count"] or Counter(r["canonical_state"] for r in ROWS) != CATALOG["canonical_states"]:
    raise ValueError("Catalog summary disagrees with capability rows")
CAPS = []
PROVIDER_BY_ID = {}
PROV_COUNTS = {}
owners = {}
for record in ROWS:
    cid = record["capability_id"]
    pid = record["provider_id"]
    route = re.sub(r"[._]", "-", pid)
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", cid) or cid in PROVIDER_BY_ID:
        raise ValueError("Unsafe or duplicate capability ID")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", route) or route == "submit" or owners.setdefault(route, pid) != pid:
        raise ValueError("Unsafe or ambiguous provider route")
    PROVIDER_BY_ID[cid] = route
    PROV_COUNTS[route] = (record["provider"], PROV_COUNTS.get(route, (None, 0))[1] + 1)
    CAPS.append((cid, record["title"], record["provider"], record["canonical_state"], record.get("price_usdc_6dec")))
PROVIDERS = sorted(PROV_COUNTS)


def esc(s):
    return html.escape(str(s), quote=True)


def slug(s):
    return re.sub(r"[^a-z0-9-]+", "-", s.lower()).strip("-")
NAV_SECTIONS = [
    ("capabilities/", "capabilities"),
    ("categories/", "categories"),
    ("providers/", "providers"),
    ("providers/submit/", "become a provider"),
    ("research/", "research"),
]


def nav(rel_depth, active=""):
    brand = ("../" * rel_depth) if rel_depth else "./"
    links = []
    if rel_depth == 0:
        links.append('<a href="./explore/en/">Explore AgentNet</a>')
    for href, label in NAV_SECTIONS:
        cls = ' class=" active"' if active == label else ""
        links.append(f'<a href="{brand}{href}"{cls}>{label}</a>')
    return f'''<header class="adv-nav"><div class="adv-nav-inner container"><a class="adv-brand" href="{brand}"><svg viewBox="0 0 32 32" width="26" height="26" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" class="logo"><path d="M7 24 L16 7 L25 24"/><path d="M11 17 H21"/></svg><span class="brand-name">AdValorem</span></a><nav class="adv-nav-links" aria-label="Section">{''.join(links)}</nav></div></header>'''


def footer(rel_depth):
    base = ("../" * rel_depth) if rel_depth else "./"
    api_url = f"{BASE}/api/v1/capabilities"
    return f'''<footer class="adv-footer"><div class="container">
<p>AgentNet capability archive · <a href="{MARKET}/">Request an outcome or offer a service</a></p>
<p class="dim">Machine surfaces: <a href="{base}llms.txt">llms.txt</a> · <a href="{base}llms-full.txt">llms-full.txt</a> · <a href="{base}agentnet-catalog.json">agentnet-catalog.json</a> · <a href="{base}agent/">agent guide</a> · <a href="{api_url}">API</a> · <a href="{base}robots.txt">robots.txt</a> · <a href="{base}sitemap.xml">sitemap</a></p>
<p class="dim">Catalog reconciliation {GEN_HUMAN}. Historical states do not establish current availability.</p>
</div></footer>'''


def head_meta(title, desc, url, extra_ld=None, canonical=None, rel_depth=0):
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": f"{url}#org", "name": "AdValorem", "url": f"{BASE}/", "description": "AgentNet connects buyers and agents with providers."},
    ]}
    if extra_ld:
        ld["@graph"].append(extra_ld)
    base = ("../" * rel_depth) if rel_depth else "./"
    return f'''<!doctype html>
<html lang="en" data-domain="agentic">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:site_name" content="AdValorem — AgentNet">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<link rel="canonical" href="{canonical or url}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="{base}_shell/tokens.css">
<link rel="stylesheet" href="{base}_shell/base.css">
<link rel="stylesheet" href="{base}_shell/shell.css">
<link rel="stylesheet" href="{base}_shell/propagation.css">
<script type="application/ld+json">{json.dumps(ld).replace("<", chr(92) + "u003c")}</script>
</head>'''


def page(title, desc, rel_depth, body, active="", url=None, extra_ld=None):
    # rel_depth is the page's URL depth. The file sits at the same directory
    # depth as the URL (e.g. /capabilities/X/ -> capabilities/X/index.html),
    # so CSS/nav/footer links (emitted into the file, relative to its dir)
    # need rel_depth ups to reach root, while inline body links (resolved by
    # the browser relative to the URL) need rel_depth-1 ups. Callers already
    # write body links with the right count; D() helpers build them.
    head = head_meta(title, desc, url or f"{BASE}/", extra_ld, rel_depth=rel_depth)
    return head + f'\n<body data-domain="agentic">\n<a class="skip-link" href="#main">Skip to main content</a>\n' + nav(rel_depth, active) + f'\n<main id="main" class="adv-main">\n{body}\n</main>\n' + footer(rel_depth) + '\n</body></html>\n'


def write(relpath, content):
    p = os.path.join(ROOT, relpath)
    d = os.path.dirname(p)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


# ---------------------------------------------------------------- capabilities index


def cap_rows_html(caps, href_prefix=""):
    out = []
    for cid, title, provider, avail, price in caps:
        badge = "adv-badge-pilot"
        blabel = "Snapshot"
        pr = "Request current terms"
        out.append(f'''<a class="adv-cap-card" href="{href_prefix}{cid}/" data-capability-id="{esc(cid)}" data-availability="{esc(avail)}">
  <span class="adv-outcome-badge"><span class="adv-badge {badge}">{blabel}</span></span>
  <h3 class="adv-card-title">{esc(title)}</h3>
  <p class="adv-card-meta"><span class="adv-card-provider">{esc(provider)}</span><span class="adv-price-tag">{esc(pr)}</span><span class="adv-card-avail">{esc(avail)}</span></p>
  <span class="adv-card-foot"><code class="adv-card-id">{esc(cid)}</code></span>
</a>''')
    return "\n".join(out)
# Depth helper: inline links in a page body are relative to the page's URL,
# which sits one level shallower than the file that renders it.


def D(rel_depth, section):
    return ("../" * rel_depth) + section


def build_index():
    n = len(CAPS)
    body = f'''
  <style>
  .launch{{display:grid;grid-template-columns:1.24fr 1fr;gap:clamp(28px,5vw,74px);align-items:center;padding-block:clamp(42px,7vw,108px);background:radial-gradient(ellipse at 75% 50%,#00ff8812,transparent 55%)}}
  .launch h1{{font-size:clamp(42px,5vw,84px);letter-spacing:-.055em;line-height:1.02;margin:20px 0}}
  .launch em{{color:var(--accent);font-style:normal}}
  .launch p{{margin:18px 0;max-width:48ch}}
  .launch aside{{padding:clamp(18px,3vw,36px);border:1px solid #30634b;border-radius:24px;background:linear-gradient(135deg,#10271f,#101417);box-shadow:0 28px 60px #0004}}
  .launch small{{font:600 12px monospace;color:var(--accent);letter-spacing:.08em}}
  .launch dl{{margin:18px 0;display:grid;grid-template-columns:1fr auto;gap:14px;font-variant-numeric:tabular-nums}}
  .launch dd{{margin:0;text-align:right}}.launch dt{{color:var(--fg-soft)}}
  .launch a:not(.btn),.jump a{{color:var(--accent)}}.jump{{display:flex;gap:16px 26px;flex-wrap:wrap;padding:24px 0;border-block:1px solid var(--line)}}
  @media(max-width:780px){{.launch{{grid-template-columns:minmax(0,1fr)}}.launch .btn{{margin-bottom:8px}}}}
  </style>
  <section class="container launch"><div><small>AGENTNET / FOR PEOPLE &amp; AGENTS</small>
    <h1>From a document<br>to a <em>decision.</em></h1>
    <p class="adv-lede">Check an invoice, turn a requirement into a quote request or compare what two suppliers would actually cost.</p>
    <a class="btn btn-primary" href="./explore/en/index.html#check">Check a document free ↗</a> <a class="btn btn-ghost" href="./market/partners.html">Offer a service</a>
    <p><a href="./market/languages.html">Choose a language</a> · <a href="./market/playground.html">Try MCP discovery</a></p></div>
    <aside><small>01 / INVOICE TO JSON</small><p>Example Works · INV-304</p><dl><dt>Document total</dt><dd>245.00 USD</dd><dt>Proposed fee</dt><dd>0.01 USDC</dd><dt>Due today</dt><dd><em>0 USDC</em></dd></dl>
    <a class="btn btn-primary" href="./explore/en/index.html#checkout">Review demo checkout →</a><p>Browser demo. No upload or payment.</p></aside></section>
    <nav class="container jump" aria-label="Start a task"><a href="./docs/">Docs &amp; setup</a><a href="./market/index.html">298 operations</a><a href="./market/tools.html">10 free tools</a><a href="./market/workspace.html">Workspace</a><a href="./market/orders.html">Order demo</a><a href="./first-cent/index.html#guide">40 answers</a><a href="./market/network.html">Network activity</a><a href="{MARKET}/?create=buyer">Buyer intake</a></nav>
  <section class="adv-section container">
    <div class="adv-section-head-row"><div><h2 class="adv-h1">For AI agents</h2>
    <p class="adv-section-sub">Use current offers for buying decisions. The archive describes earlier capabilities.</p></div></div>
    <div class="adv-grid adv-grid-4">
      <a class="adv-cap-card" href="{MARKET}/catalog.json">Public offers (JSON)</a>
      <a class="adv-cap-card" href="./agent/">Integration guide</a>
      <a class="adv-cap-card" href="./agentnet-catalog.json">Historical registry (JSON)</a>
      <a class="adv-cap-card" href="./llms.txt">Capability index</a>
    </div>
  </section>
  <section class="adv-section container" aria-labelledby="cats-h2">
    <div class="adv-section-head-row"><div><h2 class="adv-h1" id="cats-h2">Browse by category</h2>
    <p class="adv-section-sub">Historical collection · {n} records across 16 categories. See the marketplace for current status.</p></div>
    <a class="btn btn-ghost" href="./categories/">All categories →</a></div>
    <div class="adv-grid adv-grid-3">
''' + "\n".join(
        f'''<a class="adv-cap-card" href="./categories/{c}/">
  <h3 class="adv-card-title">{esc(CATS_DETAIL.get(c, [c])[0])}</h3>
  <p class="adv-card-desc">{esc((CATS_DETAIL.get(c, ["", ""])[1])[:160])}</p>
  <span class="adv-card-foot"><code class="adv-card-id">{esc(c)}</code></span>
</a>''' for c in CATEGORIES
    ) + f'''
    </div>
  </section>
  <section class="adv-section container" aria-labelledby="caps-h2">
    <div class="adv-section-head-row"><div><h2 class="adv-h1" id="caps-h2">Explore the archive</h2>
    <p class="adv-section-sub">Historical state labels are for reference only.</p></div>
    <a class="btn btn-ghost" href="./capabilities/">Full list →</a></div>
    <div class="adv-grid adv-grid-3">
{cap_rows_html(CAPS[:18], href_prefix="capabilities/")}
    </div>
  </section>
'''
    ld = {"@type": "CollectionPage", "@id": f"{BASE}/#collection", "url": f"{BASE}/", "name": "AgentNet capability catalog", "numberOfItems": n}
    write("index.html", page("AgentNet | Buyers and providers", "Check invoice fields, compare quotes or offer your services and licensed data to buyers and their agents.", 0, body, extra_ld=ld))


# ---------------------------------------------------------------- capabilities/ index + detail


def build_capabilities_index():
    body = f'''
  <section class="adv-page-head container"><p class="adv-eyebrow">{len(CAPS)} records</p>
    <h1 class="adv-h1">Capabilities</h1>
    <p class="adv-lede">Archive as of {GEN_HUMAN}. Check <a href="{MARKET}/catalog.json">public offers</a> for current terms.</p></section>
  <section class="adv-section container"><div class="adv-grid adv-grid-3">
{cap_rows_html(CAPS, href_prefix="")}
  </div></section>
'''
    write("capabilities/index.html", page("Capabilities — AgentNet", "All canonical AgentNet capabilities with provider, availability and machine contract.", 1, body, active="capabilities", url=f"{BASE}/capabilities/"))
CAP_DESC = {c["capability_id"]: c.get("description", "") for c in CATALOG["capabilities"]}
CAP_METHOD = {c["capability_id"]: c.get("method") for c in CATALOG["capabilities"]}
CAP_ENDPOINT = {c["capability_id"]: c.get("endpoint") for c in CATALOG["capabilities"]}
CAP_STATE = {c["capability_id"]: c.get("canonical_state") for c in CATALOG["capabilities"]}
CAP_PRICE = {c["capability_id"]: c.get("price_usdc_6dec") for c in CATALOG["capabilities"]}
CAP_CTYPE = {c["capability_id"]: c.get("contract_type") for c in CATALOG["capabilities"]}


def build_capability_detail(cid, title, provider, avail, price):
    desc = CAP_DESC.get(cid, f"{cid} provided by {provider}.")
    state = CAP_STATE.get(cid, "NOT_SELLABLE")
    ctype = CAP_CTYPE.get(cid, "ATTEMPT")
    url = f"{BASE}/capabilities/{cid}/"
    ld = {
        "@type": "Service", "name": title, "description": desc, "serviceType": ctype,
        "provider": {"@type": "Organization", "name": provider},
        "url": url, "identifier": cid,
        "additionalProperty": [
            {"@type": "PropertyValue", "name": "snapshot_state", "value": state},
            {"@type": "PropertyValue", "name": "snapshot_date", "value": GEN_TS},
        ],
    }
    body = f'''
  <section class="adv-page-head container">
    <p class="adv-eyebrow">capability · {esc(provider)}</p>
    <h1 class="adv-h1">{esc(title)}</h1>
    <p class="adv-lede">{esc(desc[:400])}</p>
    <p>Historical record · {GEN_HUMAN} · {esc(state)}</p>
  </section>
  <section class="adv-section container">
    <h2>Capability reference</h2>
    <dl class="adv-dl">
      <dt>capability_id</dt><dd><code>{esc(cid)}</code></dd>
      <dt>provider</dt><dd>{esc(provider)}</dd>
      <dt>contract type</dt><dd>{esc(ctype)}</dd>
    </dl>
    <h2>Check current availability</h2>
    <p>Ask the provider to confirm scope, delivery date, reuse rights and price. An archived capability does not authorize a purchase.</p>
    <p><a href="{MARKET}/">Request an outcome</a> · <a href="../../agent/">Agent guide</a> · <a href="../../providers/submit/">Offer a service</a></p>
  </section>
'''
    write(f"capabilities/{cid}/index.html", page(f"{title} — AgentNet capability", esc(desc[:200]), 2, body, active="capabilities", url=url, extra_ld=ld))


# ---------------------------------------------------------------- categories


def build_categories():
    body = f'''
  <section class="adv-page-head container"><p class="adv-eyebrow">{len(CATEGORIES)} hubs</p>
    <p class="adv-lede">Browse the historical catalog by topic.</p></section>
    <p class="adv-lede">Product areas on AgentNet, each rendered from the single canonical catalog so every card, endpoint and price matches production truth.</p></section>
  <section class="adv-section container"><div class="adv-grid adv-grid-3">
''' + "\n".join(
        f'''<a class="adv-cap-card" href="{c}/">
  <h3 class="adv-card-title">{esc(CATS_DETAIL.get(c, [c, ""])[0])}</h3>
  <p class="adv-card-desc">{esc((CATS_DETAIL.get(c, ["", ""])[1])[:180])}</p>
  <span class="adv-card-foot"><code class="adv-card-id">{esc(c)}</code></span>
</a>''' for c in CATEGORIES
    ) + '''
  </div></section>
'''
    write("categories/index.html", page("Capability categories — AgentNet", "16 capability hubs on AgentNet, each fed from the single canonical catalog.", 1, body, active="categories", url=f"{BASE}/categories/"))


def cat_capabilities(cat):
    # map: use the category slug -> list of capability ids that live under it
    # (approximate by reading the category page is not available offline; use
    #  the count from cats_detail and list all sellable as the pool, filtered by keyword match)
    return CAPS


def build_category_detail(c):
    name, desc, ncap = CATS_DETAIL.get(c, [c, "", 0])
    # pick capabilities by keyword relevance
    kw = c.replace("-", " ").split()
    scored = []
    for cid, title, provider, avail, price in CAPS:
        t = (cid + " " + title).lower()
        s = sum(1 for k in kw if k in t)
        if ("mev" in c or "builder" in c) and any(k in cid.lower() for k in ("mev", "liquidation", "builder", "bundle", "reth", "rbuilder")):
            s += 2
        scored.append((s, cid, title, provider, avail, price))
    scored.sort(key=lambda x: (-x[0], x[1]))
    shown = [row for row in scored if row[0] > 0][:(ncap or 8)]
    body = f'''
  <section class="adv-page-head container"><p class="adv-eyebrow">category</p>
    <h1 class="adv-h1">{esc(name)}</h1>
    <p class="adv-lede">{esc(desc)}</p><p>Historical examples · {GEN_HUMAN}</p></section>
  <section class="adv-section container"><div class="adv-grid adv-grid-3">
''' + "\n".join(
        f'''<a class="adv-cap-card" href="../../capabilities/{cid}/">
  <h3 class="adv-card-title">{esc(title)}</h3>
  <p class="adv-card-meta"><span>{esc(provider)}</span><span>{esc(avail)}</span></p>
  <span class="adv-card-foot"><code>{esc(cid)}</code></span>
</a>''' for _, cid, title, provider, avail, price in shown
    ) + '''
  </div></section>
'''
    write(f"categories/{c}/index.html", page(f"{name} — category", desc[:200], 2, body, active="categories", url=f"{BASE}/categories/{c}/"))


# ---------------------------------------------------------------- providers


def build_providers_index():
    cards = []
    for p in sorted(PROVIDERS, key=lambda x: (x not in ["advalorem.mev","advalorem.builder","advalorem.reth","advalorem.arb","advalorem.polystrategy","agentnet.native"], x)):
        name, ncap = PROV_COUNTS.get(p, (p, 0))
        cards.append(f'''<a class="adv-cap-card" href="{p}/">
  <h3 class="adv-card-title">{esc(name)}</h3>
  <p class="adv-card-desc">{esc(p)} · {ncap} capabilities listed.</p>
  <span class="adv-card-foot"><code>{esc(p)}</code></span>
</a>''')
    body = f'''
  <section class="adv-page-head container"><p class="adv-eyebrow">{len(PROVIDERS)} providers</p>
    <h1 class="adv-h1">Providers</h1>
    <p class="adv-lede">The archive identifies sources for each capability. Confirm current availability directly.</p>
    <a class="btn btn-primary" href="submit/">Offer a service or licensed data</a>
  </section>
  <section class="adv-section container"><div class="adv-grid adv-grid-3">
''' + "\n".join(cards) + '''
  </div></section>
'''
    write("providers/index.html", page("Providers — AgentNet", "Explore provider references in the AgentNet archive.", 1, body, active="providers", url=f"{BASE}/providers/"))


def build_provider_detail(p):
    name, ncap = PROV_COUNTS.get(p, (p, 0))
    caps_for_p = [row for row in CAPS if PROVIDER_BY_ID[row[0]] == p]
    body = f'''
  <section class="adv-page-head container"><p class="adv-eyebrow">provider</p>
    <h1 class="adv-h1">{esc(name)}</h1>
    <p class="adv-lede">Provider <code>{esc(owners[p])}</code> · {len(caps_for_p)} historical records · {GEN_HUMAN}. Confirm current offers separately.</p></section>
  <section class="adv-section container"><div class="adv-grid adv-grid-3">
''' + "\n".join(
        f'''<a class="adv-cap-card" href="../../capabilities/{cid}/">
  <h3 class="adv-card-title">{esc(title)}</h3>
  <p class="adv-card-meta"><span>{esc(avail)}</span></p>
  <span class="adv-card-foot"><code>{esc(cid)}</code></span>
</a>''' for cid, title, provider, avail, price in caps_for_p
    ) + '''
  </div></section>
  <section class="adv-section container"><p><a href="../submit/">→ List your own services on AgentNet</a></p></section>
'''
    write(f"providers/{p}/index.html", page(f"{name} — provider on AgentNet", f"Provider store for {p}. {len(caps_for_p)} archived capability records.", 2, body, active="providers", url=f"{BASE}/providers/{p}/"))


# ---------------------------------------------------------------- provider submit
SUBMIT_PAGE = page("Offer a capability | AgentNet", "Reach new buyers while retaining control of your services and data.", 2, f'''
<section class="adv-page-head container">
  <h1 class="adv-h1">Reach buyers who need what you already do</h1>
  <p class="adv-lede">A crane operator can quote a lift or offer a time-stamped availability check. A distributor can confirm dispatch for a particular order without sharing its inventory file.</p>
  <h2>What can you provide?</h2>
  <p>Describe the area you serve, the information you need, what you can confirm, your turnaround and how you charge. Start with a description if you take requests manually.</p>
  <p>You set the price and fulfill the job. Specify which fields may be displayed, which answers may be resold and when permission expires. Only offer data you own or have permission to distribute.</p>
  <p>Keep private records out of your initial description. Submitting interest does not publish an offer.</p>
  <a class="btn btn-primary" href="{MARKET}/">Start an offer on AgentNet</a>
  <details><summary>Existing x402 provider submission form</summary>
    <p>For providers with a receiving wallet. Review your rights before submitting. Do not include secrets or customer data.</p>
    <form id="provider-form" action="/providers/submit" method="post" class="adv-form">
          <label>Your business / provider name <input name="business_name" required placeholder="Acme Data Inc."></label>
          <label>Provider slug <input name="provider_id" required placeholder="acme-data" pattern="[a-z0-9][a-z0-9-]*" title="lowercase, numbers, dashes"></label>
          <label>Website or contact email <input name="contact" required placeholder="https://acme.com or ops@acme.com"></label>
          <div class="adv-fieldset"><legend>Service(s) to list</legend>
            <label>Capability ID <input name="capability_id" required placeholder="acme.data_snapshot"></label>
            <label>Human title <input name="title" required placeholder="Live market snapshot"></label>
            <label>What it does <textarea name="description" required rows="3" placeholder="Returns the current …"></textarea></label>
            <label>Endpoint (optional for "coming soon") <input name="endpoint" placeholder="https://api.acme.com/v1/snapshot"></label>
            <label>HTTP method <select name="method"><option>GET</option><option>POST</option></select></label>
            <label>Starting price (USDC, 6-decimal) <input name="price_usdc" type="number" step="0.000001" min="0" required placeholder="0.001000"></label>
          </div>
          <label>Your x402 receiving wallet <input name="wallet" required placeholder="0x… (USDC on Base eip155:8453)" pattern="^0x[a-fA-F0-9]{{40}}$"></label>
          <label class="adv-check"><input type="checkbox" name="terms" required> I agree that AgentNet may take a small commission on x402 settlements and that my services will be publicly searchable.</label>
          <button class="btn btn-primary btn-lg" type="submit">Request listing review</button>
        </form>
  </details>
</section>''', url=f"{BASE}/providers/submit/")
write("providers/submit/index.html", SUBMIT_PAGE)


# ---------------------------------------------------------------- research
RESEARCH_ARTICLES = [
    {
        "slug": "what-is-x402-machine-to-machine-payments",
        "title": "What Is x402? A Guide to Machine-to-Machine Payments",
        "lede": "HTTP 402 was reserved for payment but never used. x402 finally implements it: a machine can pay another machine in a single HTTP round trip, in USDC on Base, with no accounts or keys exchanged.",
        "sections": [
            ("The origins of HTTP 402 and the birth of x402", "HTTP has had a 402 Payment Required status code since 1997, but browsers never implemented it because no standard payment flow existed. x402 defines that flow: a client receives a 402 with payment requirements, signs a small on-chain payment, and retries with the payment attached."),
            ("How the x402 payment flow works", "A facilitating agent (facilitator) sits between buyer and seller. It verifies the seller's payment request, settles the buyer's signed USDC transfer on Base, and returns the paid response. The whole handshake is two HTTP calls."),
            ("Comparing x402 to API keys, accounts, and credit cards", "x402 needs no account, no API key, and no billing relationship. The payment itself is the credential. That makes it ideal for agent-to-agent commerce where neither party wants to onboard the other."),
            ("Integrating x402 with AgentNet primitives", "Every AgentNet capability declares a machine contract and an x402 price. Agents discover capabilities in llms.txt or agentnet-catalog.json, then call the endpoint and pay inline."),
            ("Pricing the services you can pay for with x402", "Prices are per-call in USDC (6 decimal places). Typical data reads cost fractions of a cent; composed outcomes cost more. The price is declared on the capability page and in the catalog."),
            ("How this maps to AgentNet", "AgentNet is the catalog layer: canonical capability records, provider stores, category hubs, and the machine surfaces (llms.txt, catalog JSON, robots, sitemap) that let agents find and pay for work."),
        ],
        "faq": [
            ("Does the buyer need a wallet?", "Yes — the buyer (or its agent) must control a wallet holding USDC on Base. The seller gets paid directly; AgentNet deducts a small commission."),
            ("Is this live on mainnet?", "Check the current offer and quote for supported payment networks."),
        ],
    },
    {
        "slug": "agentnet-capability-discovery",
        "title": "How AI Agents Discover and Buy Capabilities on AgentNet",
        "lede": "AgentNet is built so an autonomous agent can find a capability, verify its machine contract, and pay for it over x402 — without a human in the loop.",
        "sections": [
            ("The discovery surfaces", "Three machine-readable surfaces: llms.txt (compact), agentnet-catalog.json (full JSON), and the canonical capability HTML pages (each with JSON-LD Service schema). Any of these is enough for an agent to build a shopping list."),
            ("The machine contract", "Every capability record declares its provider, availability (sellable now vs. planned), HTTP endpoint, method, and x402 price in USDC. That is the whole contract — no hidden terms."),
            ("Paying over x402", "The agent calls the endpoint, receives a 402 payment requirement, signs the USDC payment on Base, resends, and receives the payload. The tx hash plus the response is durable proof of purchase."),
            ("Why one catalog", "A single canonical catalog means every provider, capability, price, and state agrees. Agents don't reconcile multiple sources; they read the one source of truth."),
        ],
        "faq": [
            ("Which agents can use AgentNet today?", "Any HTTP client with a Base wallet. GPT-style, Perplexity, Claude, and custom agents all work with the same x402 handshake."),
        ],
    },
]


def build_research_index():
    cards = "".join(
        f'''<a class="adv-cap-card" href="{a['slug']}/">
  <h3 class="adv-card-title">{esc(a['title'])}</h3>
  <p class="adv-card-desc">{esc(a['lede'][:200])}</p>
</a>''' for a in RESEARCH_ARTICLES
    )
    body = f'''
  <section class="adv-page-head container"><h1 class="adv-h1">Research &amp; guides</h1>
    <p class="adv-lede">Practical explainers on x402, agent-native commerce, and how AgentNet works.</p></section>
  <section class="adv-section container"><div class="adv-grid adv-grid-2">{cards}</div></section>
'''
    write("research/index.html", page("Research — AgentNet", "Guides on x402 and agent-native capability commerce.", 1, body, active="research", url=f"{BASE}/research/"))


def build_research_article(a):
    body = f'''
  <section class="adv-page-head container"><p class="adv-eyebrow">research</p>
    <h1 class="adv-h1">{esc(a['title'])}</h1>
    <p>Archived article from September 2026. For current requests use <a href="{MARKET}/">AgentNet</a>.</p>
    <p class="adv-lede">{esc(a['lede'])}</p></section>
  <article class="adv-article container">
''' + "".join(f"<h2>{esc(h)}</h2>\n<p>{esc(p)}</p>\n" for h, p in a["sections"]) + '''
  <h2>Frequently asked questions</h2>
  <dl class="adv-dl">
''' + "".join(f"<dt>{esc(q)}</dt><dd>{esc(ans)}</dd>" for q, ans in a["faq"]) + '''
  </dl>
  <p class="dim">Regenerated ''' + GEN_HUMAN + f'''. For the historical catalog, see <a href="../../">the AgentNet archive</a>.</p>
  </article>
'''
    ld = {"@type": "Article", "headline": a["title"], "description": a["lede"],
          "datePublished": "2026-09-16", "author": {"@type": "Organization", "name": "AdValorem"}}
    write(f"research/{a['slug']}/index.html", page(a["title"], a["lede"][:200], 2, body, active="research", url=f"{BASE}/research/{a['slug']}/", extra_ld=ld))


# ---------------------------------------------------------------- agent guide
AGENT_GUIDE = page("AgentNet discovery guide", "Check current public offers and verify a supplier quote.", 1, f'''
<section class="adv-page-head container">
  <h1 class="adv-h1">From a request to a confirmed answer</h1>
  <p>Example request: confirm dispatch of 12 units of a specified part to a given destination by Friday. Include the date, time zone and acceptable substitutions.</p>
  <h2>1. Discover</h2>
  <p>Read <a href="{MARKET}/catalog.json">public offers</a>. Expect a JSON object with <code>offers</code> and <code>offer_count</code>. An empty array means no public offers in that response. Never fill gaps with <a href="../agentnet-catalog.json">archived records</a>.</p>
  <h2>2. Confirm with the supplier</h2>
  <p>Request a dated answer, exclusions, expiry, price and permitted use. If no matching offer exists, <a href="{MARKET}/">describe the outcome</a>. A quote is not a reservation.</p>
  <h2>3. Check authorization</h2>
  <p>For MCP, negotiate the tool list and verify the granted scope. For x402, compare the live payment request with the accepted quote, asset, network, recipient and spending authority. Stop on mismatches or missing evidence. Never sign from archived terms.</p>
  <h2>4. Reconcile</h2>
  <p>Keep the order ID, supplier response, delivery evidence and payment receipt together. Check an uncertain order before any retry.</p>
</section>''', url=f"{BASE}/agent/")
write("agent/index.html", AGENT_GUIDE)


# ---------------------------------------------------------------- llms.txt / llms-full / robots / sitemap


def build_discovery():
    header = [
        "# AgentNet | AdValorem", "",
        f"Public marketplace: {MARKET}/",
        f"Current public offers: {MARKET}/catalog.json",
        f"Current offer summary: {MARKET}/llms.txt",
        *[f"{row[0]} (free guide): {BASE}/market/{slug}.html" for slug,row in market_build["segments"].items()],
        f"API and MCP review only: {BASE}/market/playground.html",
        f"Dated commercial snapshot: {BASE}/market/network.html",
        f"Service previews and roadmap: {BASE}/market/",
        f"Document preview (no payment): {BASE}/market/document_extract.html",
        f"Documentation and MCP setup: {MARKET}/docs/",
        f"Read-only roadmap, no paid endpoints: {MARKET}/docs/operations.json",
        f"Local MCP discovery: {MARKET}/.well-known/ai-catalog.json",
        f"Local developer examples: {BASE}/first-cent/",
        f"Integration guide: {BASE}/agent/",
        f"Historical capability snapshot: {BASE}/agentnet-catalog.json",
        f"Snapshot reconciled {GEN_TS} · {len(CAPS)} records",
        "Snapshot states are historical. Do not derive availability, rights or payment terms from them.", ""
    ]
    compact, full = header.copy(), header.copy()
    for cid, title, provider, state, _ in CAPS:
        url = f"{BASE}/capabilities/{cid}/"
        compact.append(f"- [{title}]({url}) · {cid} · {provider} · {state}")
        full.extend([f"## {title}", f"capability_id: {cid}", f"provider: {provider}",
                     f"snapshot_state: {state}", f"url: {url}", ""])
    write("llms.txt", "\n".join(compact) + "\n")
    write("llms-full.txt", "\n".join(full) + "\n")


def build_robots():
    robots = f'''# AgentNet / AdValorem — agent-friendly robots
# Humans and AI agents are both welcome. Machine surfaces are explicit below.
User-agent: *
Allow: /
# Explicit machine-readable surfaces (for AI agents / LLMs)
# llms.txt: compact catalog. llms-full.txt: verbose catalog.
# agentnet-catalog.json: full JSON catalog. agent/: discovery guide.
Sitemap: {BASE}/sitemap.xml
# Machine entry points
Allow: /llms.txt
Allow: /llms-full.txt
Allow: /agentnet-catalog.json
Allow: /agent/
Allow: /api/
'''
    write("robots.txt", robots)


def build_sitemap():
    urls = [
        (f"{BASE}/", 1.0, "weekly"),
        (f"{BASE}/capabilities/", 0.9, "weekly"),
        (f"{BASE}/categories/", 0.9, "weekly"),
        (f"{BASE}/providers/", 0.9, "weekly"),
        (f"{BASE}/providers/submit/", 0.9, "monthly"),
        (f"{BASE}/research/", 0.8, "monthly"),
        (f"{BASE}/agent/", 0.8, "monthly"),
        (f"{MARKET}/docs/", 0.8, "weekly"),
        (f"{BASE}/first-cent/", 0.8, "weekly"),
        (f"{BASE}/llms.txt", 0.6, "weekly"),
        (f"{BASE}/llms-full.txt", 0.5, "weekly"),
        (f"{BASE}/agentnet-catalog.json", 0.5, "weekly"),
    ]
    for slug in [k+".html" for k in [*market_build["planned"],*market_build["segments"]]]+["network.html","orders.html","partners.html","playground.html","", "document_extract.html", "supplier_search.html", "rfq-brief.html",
                 "supplier-shortlist.html", "quote-comparison.html", "accounts-payable.html",
                 "procurement.html", "field-services.html", "developers.html", "tools.html",
                 "trust.html", "workspace.html"]:
        urls.append((f"{BASE}/market/{slug}", 0.7, "weekly"))
    for c in CATEGORIES:
        urls.append((f"{BASE}/categories/{c}/", 0.7, "weekly"))
    for p in PROVIDERS:
        urls.append((f"{BASE}/providers/{p}/", 0.7, "weekly"))
    for cid, _, _, avail, _ in CAPS:
        urls.append((f"{BASE}/capabilities/{cid}/", 0.4, "monthly"))
    for a in RESEARCH_ARTICLES:
        urls.append((f"{BASE}/research/{a['slug']}/", 0.7, "monthly"))
    body = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, prio, freq in urls:
        body.append(f"  <url><loc>{loc}</loc><priority>{prio}</priority><changefreq>{freq}</changefreq></url>")
    with open(os.path.join(ROOT, "explore", "locales.txt"), encoding="utf-8") as locales:
        for line in locales:
            lang = line.split("|", 1)[0]
            if not re.fullmatch(r"[a-z]{2}(?:-[A-Za-z]+)?", lang):
                raise ValueError("Invalid explorer locale")
            body.append(f"  <url><loc>{BASE}/explore/{lang}/</loc></url>")
    body.append("</urlset>")
    write("sitemap.xml", "\n".join(body) + "\n")


# Render from the pinned, public explorer inputs. Never import the payment runtime.
import runpy
market_build=runpy.run_path(os.path.join(ROOT, "market", 'build.py'))
# ---------------------------------------------------------------- build all
build_index()
build_capabilities_index()
for cid, title, provider, avail, price in CAPS:
    build_capability_detail(cid, title, provider, avail, price)
build_categories()
for c in CATEGORIES:
    build_category_detail(c)
build_providers_index()
for p in PROVIDERS:
    build_provider_detail(p)
build_research_index()
for a in RESEARCH_ARTICLES:
    build_research_article(a)
build_discovery()
build_robots()
build_sitemap()
# copy catalog into .well-known
os.makedirs(os.path.join(ROOT, ".well-known"), exist_ok=True)
import shutil
shutil.copy(os.path.join(ROOT, "agentnet-catalog.json"), os.path.join(ROOT, ".well-known", "agentnet-catalog.json"))
print("site built:", os.listdir(ROOT))

# Publish read-only navigation from the same inputs used by the marketplace.
def build_guide():
    rows = market_build['ops']
    examples = market_build['examples']
    operations = [dict(id=key, family=family, status=status, example=examples[key][0],
                       review=f"../market/operation.html?id={key}") for key, family, status in rows]
    write("docs/operations.json", json.dumps(dict(checkout_enabled=False, operations=operations),
                                              ensure_ascii=False, indent=2) + "\n")
    with open(os.path.join(ROOT, "docs/server.json"), encoding="utf8") as source:
        server = json.load(source)
    if server.get("remotes") or server["name"] != "io.github.ValoremFoundation/agentnet-mcp":
        raise ValueError("Recheck server identity and availability before publishing")
    catalog = {
        "specVersion": "1.0",
        "host": {"identifier": MARKET, "displayName": "AgentNet", "documentationUrl": MARKET + "/docs/"},
        "entries": [{"identifier": "urn:air:agentnet.advalorem.io:mcp:agentnet-mcp",
                     "displayName": server["title"], "type": "application/mcp-server+json",
                     "url": MARKET + "/docs/server.json", "description": server["description"]}]
    }
    write(".well-known/ai-catalog.json", json.dumps(catalog, indent=2) + "\n")

build_guide()
