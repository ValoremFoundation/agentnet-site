"""Public observations only. Job success means the probe ran, never that a payment succeeded."""
from datetime import datetime, timezone
from functools import lru_cache
import os
from pathlib import Path
import sys
from check_routes import DEST, ORIGIN, fetch, public_get

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from discovery import first_cent, get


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
    # Aggregate totals cannot identify a specific purchase. Keep observing
    # until a reviewed workflow change retires the schedule after reconciliation.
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
        from io import BytesIO
        from unittest.mock import patch

        # A positive aggregate could be from a different product. Even then,
        # both hosts must be checked. No outbound requests in this regression.
        totals = b'{"external_fulfilled":1,"verified_revenue_usd_micros":10000}'
        page = '<div id="terms">Payment unavailable</div><textarea id="document"></textarea>'
        with patch('urllib.request.OpenerDirector.open', return_value=BytesIO(totals)) as network, \
                patch('__main__.get', return_value=(503, '', '', '')) as discovery, \
                patch('__main__.public_get', return_value=(200, '', page)) as read:
            result = observe()
            network.assert_not_called()
            for host in ('agentnet', 'agentic'):
                for path in ('catalog.json', 'llms.txt'):
                    discovery.assert_any_call((host, path))
            for host in (DEST, ORIGIN):
                read.assert_any_call(host + '/explore/en/index.html')
                read.assert_any_call(host + '/market/operation.html?id=document_extract')
                assert host + ' checkout: preview only' in result
                assert host + ' product: unexpected page' in result
        assert route('FAIL unexpected destination').startswith('FAIL')
        assert route(('', '<html>home</html>')) == 'unexpected page'
        assert route(('', 'id="terms" id="document" Payment unavailable')) == 'preview only'
    else:
        line = datetime.now(timezone.utc).isoformat() + ' | ' + observe()
        print(line)
        if os.getenv('GITHUB_STEP_SUMMARY'):
            with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf8') as f:
                print('Public observations only. No payment tested.\\n\\n' + line, file=f)
