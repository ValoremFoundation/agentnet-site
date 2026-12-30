"""Public observations only. Job success means the probe ran, never that a payment succeeded."""
from datetime import datetime, timezone
from functools import lru_cache
import json
import os
from pathlib import Path
import sys
from urllib.request import build_opener
from check_routes import DEST, ORIGIN, NoRedirect, fetch, public_get

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from discovery import first_cent, get


def reported(data):
    return (type(data.get('external_fulfilled')) is int and data['external_fulfilled'] >= 1
            and type(data.get('verified_revenue_usd_micros')) is int
            and data['verified_revenue_usd_micros'] >= 10000)


def route(response):
    if isinstance(response, str):
        return response
    _, html = response
    if 'id="terms"' not in html or 'id="document"' not in html:
        return 'unexpected page'
    if 'Payment unavailable' in html:
        return 'preview only'
    return 'changed, check manually'


def observe():
    try:
        with build_opener(NoRedirect).open(
                'https://raw.githubusercontent.com/ValoremFoundation/agentnet/main/catalog/commerce.json',
                timeout=8) as response:
            if reported(json.loads(response.read(65536))):
                return 'External revenue reported. Probes paused pending first-sale reconciliation.'
    except (OSError, ValueError, AttributeError):
        pass  # GitHub data unavailable. Continue with fixed public reads.
    rows = {(h,p):get((h,p)) for h in ('agentnet','agentic') for p in ('catalog.json','llms.txt')}
    state = first_cent(rows)
    reader = lru_cache(maxsize=12)(public_get)
    summary = [f"Listing: {state['listing']}", f"Discovery issues: {len(state['errors'])}"]
    for origin in (DEST, ORIGIN):
        result = fetch(origin + '/explore/en/index.html#checkout', reader)
        summary.append(origin + ' checkout: ' + route(result))
        product = fetch(origin + '/market/operation.html?id=document_extract', reader)
        status = product if isinstance(product,str) else (
            'product route found' if 'operation.js' in product[1] else 'unexpected page')
        summary.append(origin + ' product: ' + status)
    return ' | '.join(summary)


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        assert not reported(dict(external_fulfilled=0, verified_revenue_usd_micros=10000))
        assert not reported(dict(external_fulfilled=True, verified_revenue_usd_micros=10000))
        assert reported(dict(external_fulfilled=1, verified_revenue_usd_micros=10000))
        assert route('FAIL unexpected destination').startswith('FAIL')
        assert route(('', '<html>home</html>')) == 'unexpected page'
        assert route(('', 'id="terms" id="document" Payment unavailable')) == 'preview only'
    else:
        line = datetime.now(timezone.utc).isoformat() + ' | ' + observe()
        print(line)
        if os.getenv('GITHUB_STEP_SUMMARY'):
            with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf8') as f:
                print('Public observations only. No payment tested.\\n\\n' + line, file=f)
