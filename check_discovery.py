"""Offline release checks. Run after build_site.py."""
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

root = Path(__file__).resolve().parent


def read(path):
    return (root / path).read_text(encoding="utf-8")


def require(condition, message):
    if not condition:
        raise ValueError(message)


catalog = read("agentnet-catalog.json")
require(catalog == read(".well-known/agentnet-catalog.json"), "stale mirror")
archive = json.loads(catalog)
require(archive["historical_only"] is True and archive["checkout_enabled"] is False
        and archive["payment"] is None and archive["current_offers"] == "https://agentnet.advalorem.io/catalog.json",
        "historical registry must not publish payment instructions")
records = archive["capabilities"]
owners = {}
short, full = read("llms.txt"), read("llms-full.txt")
for surface in (short, full):
    require("https://agentnet.advalorem.io/catalog.json" in surface, "missing offers URL")
    require("payTo" not in surface, "stale payment instructions")
for row in records:
    cid = row["capability_id"]
    owner = re.sub(r"[._]", "-", row["provider_id"])
    owners.setdefault(owner, set()).add(cid)
    detail = read(f"capabilities/{cid}/index.html")
    graph = json.loads(detail.split('type="application/ld+json">')[1].split("</script>")[0])
    service = graph["@graph"][-1]
    require(service["identifier"] == cid and "offers" not in service, cid)
    require(f" · {cid} · " in short and f"capability_id: {cid}\n" in full, cid)
    require(row["canonical_state"] in detail, cid)

for owner, expected in owners.items():
    page = read(f"providers/{owner}/index.html")
    ids = re.findall(r'href="../../capabilities/([^/"]+)/"', page)
    require(set(ids) == expected and len(ids) == len(expected), owner)

urls = [el.text for el in ElementTree.parse(root / "sitemap.xml").findall(".//{*}loc")]
require(len(urls) == len(set(urls)), "duplicate URL")
for url in urls:
    path = url.split("advalorem.io/")[1]
    if url.endswith("/"):
        path += "index.html"
        require(f'rel="canonical" href="{url}"' in read(path), path)
    require((root / path).is_file(), path)
form = read("providers/submit/index.html")
require('action="/providers/submit"' in form and 'pattern="^0x[a-fA-F0-9]{40}$"' in form, "form")
print(len(records), "records", len(owners), "provider IDs", len(urls), "URLs")
print(Counter(row["canonical_state"] for row in records))

# Documentation must agree with the generated marketplace, including negative availability.
guide = json.loads(read("docs/operations.json"))
assert guide["checkout_enabled"] is False
ops = guide["operations"]
assert [(i["id"], i["family"], i["status"]) for i in ops] == [tuple(i) for i in json.loads(read("explore/catalog.js").strip().removeprefix("const catalog=").removesuffix(";"))]
assert Counter(i["status"] for i in ops) == {"Planned":293,"Request only":3,"Local tests":2}
assert all(i["review"] == "../market/operation.html?id="+i["id"] and i["example"] for i in ops)
ai = json.loads(read(".well-known/ai-catalog.json"))
assert ai["specVersion"] == "1.0" and len(ai["entries"]) == 1
assert ai["entries"][0]["url"] == "https://agentnet.advalorem.io/docs/server.json"
assert ai["entries"][0]["type"] == "application/mcp-server+json"
assert not json.loads(read("docs/server.json")).get("remotes")
assert 'href="./docs/"' in read("index.html")
print("Guide parity and local-only catalog passed")

# The hosted lookup example is independent from the local registry. Test its
# pinned read-only protocol offline; production checks are opt-in by users.
assert 'href="remote_guide.py" download' in read("docs/index.html")
assert 'https://agentnet.advalorem.io/chatgpt/mcp' in read("docs/index.html")
subprocess.run([sys.executable, "-B", str(root / "docs/test_remote_guide.py")], check=True)
