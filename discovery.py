"""Public release checks. Only fixed public GETs. No credentials or purchases."""
import json, re, sys, urllib.request as req, urllib.error
from urllib.parse import urlsplit
from concurrent.futures import ThreadPoolExecutor

class Direct(req.HTTPRedirectHandler):

    def redirect_request(self, *a):
        return None

def get(key):
    host, path = key
    url = 'https://' + host + '.advalorem.io/' + path
    try:
        try:
            r = req.build_opener(Direct).open(req.Request(url, headers={'User-Agent': 'AgentNetDiscovery/1'}), timeout=8)
        except urllib.error.HTTPError as e:
            r = e
        with r:
            b = r.read(2097153)
            if len(b) > 2097152:
                raise ValueError()
            return (r.status, r.headers.get_content_type(), b.decode(), r.headers.get('Location', ''))
    except Exception as e:
        return (0, '', type(e).__name__, '')

def check_first_cent_price(offer, summary):
    """Check the advertised price only. A matching listing cannot authorize payment."""
    errors = []
    if (type(offer.get('price_micros')) is not int or offer['price_micros'] != 10000
            or offer.get('currency') != 'USDC' or offer.get('billing_unit') != 'per_request'
            or offer.get('price_policy') != 'paid'):
        errors.append('document_extract expected paid 10000 USDC micros per request in catalog.json')

    # Check the linked offer only. Another offer with the same price cannot satisfy this check.
    if summary is None:
        errors.append('document_extract price unknown in llms.txt')
    else:
        link = '](/catalog.json#offer-document_extract)'
        lines = [line for line in summary.splitlines() if link in line]
        if (len(lines) != 1 or lines[0].count('$') != 1 or lines[0].count('](') != 1
                or not re.search(r'\s\$0\.01\s*/request\s*$', lines[0].partition(link)[2])):
            errors.append('document_extract expected one linked $0.01 /request entry in llms.txt')
    return errors


def first_cent(rows):
    """Inspect a listing only. Do not call URLs supplied by the feed."""
    result = check(rows)
    result.update(product='document_extract', scope='listing_only',
                  payment_verified=False, fulfillment_verified=False)
    if 'agentnet' not in result['public_counts']:
        result['listing'] = 'unknown'
        return result
    offers = json.loads(rows[('agentnet', 'catalog.json')][2])['offers']
    if not offers:
        state = 'empty'
    elif any(not isinstance(row, dict) for row in offers):
        state = 'invalid_rows'
    else:
        matches = [row for row in offers if result['product'] in
                   (row.get('id'), row.get('operation'), row.get('operation_id'),
                    row.get('product_id'), row.get('offer_id'))]
        if not matches:
            state = 'no_matching_identifier'
        elif len(matches) > 1:
            state = 'multiple_matches_review_required'
        else:
            row = matches[0]
            if (any(row.get(key, True) is not True for key in
                    ('checkout_enabled', 'payable', 'enabled', 'active'))
                    or row.get('mode') == 'review_only'
                    or str(row.get('status', '')).strip().lower() in {
                        'planned', 'request only', 'local tests', 'disabled', 'suspended',
                        'retired', 'inactive', 'draft', 'unavailable', 'preview'}):
                state = 'explicitly_unavailable'
            else:
                state = 'listed'
                summary = (rows[('agentnet', 'llms.txt')][2]
                           if 'agentnet-text' in result['public_counts'] else None)
                result['errors'].extend(check_first_cent_price(row, summary))
    result['listing'] = state
    if state != 'listed':
        result['errors'].append('document_extract ' + state)
    return result


def check(rows):
    errors = []
    counts = {}
    for (host, path), (status, mime, body, location) in rows.items():
        key = host + '/' + path
        try:
            if status == 0:
                raise ValueError('request failed ' + body)
            if status in (301, 302, 307, 308):
                t = urlsplit(location)
                if host == 'agentic' and t.scheme == 'https' and (t.netloc == 'agentnet.advalorem.io') and (t.path == '/' + path) and (not t.query) and (not t.fragment):
                    if ('agentnet', path) in rows:
                        continue
                raise ValueError('path or host redirect')
            if host == 'agentic':
                raise ValueError('expected redirect to AgentNet')
            if path == 'roadmap':
                if status not in (401, 403):
                    raise ValueError('private route')
                continue
            if status != 200:
                raise ValueError('HTTP ' + str(status))
            if path == 'catalog.json':
                if mime != 'application/json':
                    raise ValueError('JSON MIME')
                d = json.loads(body)
                offers = d['offers']
                if not isinstance(offers, list) or type(d['offer_count']) != int or d['offer_count'] != len(offers):
                    raise ValueError('count')
                counts[host] = len(offers)
            elif path == 'llms.txt':
                if mime != 'text/plain':
                    raise ValueError('text MIME')
                match = re.search(r'(?<![\d.,])([0-9]+) published public offers?\b', body)
                if match is None:
                    raise ValueError('public offers count absent')
                counts[host + '-text'] = int(match[1])
            elif path == 'app' and (mime != 'text/html' or not body.strip()):
                raise ValueError('app MIME')
        except Exception as e:
            errors.append(key + ' ' + (str(e)[:50] if type(e) == ValueError else type(e).__name__))
    if counts.get('agentnet') != counts.get('agentnet-text'):
        errors.append('agentnet public count mismatch')
    return dict(public_counts=counts, errors=errors)
if __name__ == '__main__':
    if sys.argv[1:] in (['--live'], ['--live', '--first-cent']):
        keys = [(h, p) for h in ('agentnet', 'agentic') for p in ('catalog.json', 'llms.txt', 'app', 'roadmap')]
        with ThreadPoolExecutor(2) as pool:
            rows = dict(zip(keys, pool.map(get, keys)))
            result = first_cent(rows) if '--first-cent' in sys.argv else check(rows)
        print(json.dumps(result))
        sys.exit(bool(result['errors']))
    x = {('agentnet', 'catalog.json'): (200, 'application/json', '{"offers":[],"offer_count":0}', ''), ('agentnet', 'llms.txt'): (200, 'text/plain', '0 published public offers', '')}
    if sys.argv[1:]:
        sys.exit('Usage: python3 discovery.py [--live [--first-cent]]')
    x.update({('agentnet', 'app'): (200, 'text/html', '<html>App</html>', ''), ('agentnet', 'roadmap'): (401, 'text/html', '', '')})
    x.update({('agentic', p): (301, '', '', 'https://agentnet.advalorem.io/' + p) for _, p in list(x)})
    if check(x)['errors']:
        raise ValueError(check(x))
    cases = [
        ('agentnet', 'catalog.json', (200, 'text/html', 'SPA', '')),
        ('agentnet', 'catalog.json', (200, 'application/json', '{"offers":[],"offer_count":1}', '')),
        ('agentnet', 'llms.txt', (200, 'text/plain', '65 published public offers', '')),
        ('agentnet', 'roadmap', (200, 'text/html', 'public', '')),
        ('agentnet', 'app', (301, '', '', 'https://agentnet.advalorem.io/')),
        ('agentic', 'app', (302, '', '', 'https://agentnet.advalorem.io/')),
        ('agentic', 'catalog.json', (200, 'text/html', 'SPA', '')),
        ('agentic', 'llms.txt', (301, '', '', 'https://example.org/llms.txt'))]
    for host, path, row in cases:
        if not check({**x, (host, path): row})['errors']:
            raise ValueError((host, path))
    print(len(cases) + 1, 'offline cases passed')

    # The empty feed is structurally valid but cannot satisfy a launch check.
    price = dict(price_micros=10000, currency='USDC', billing_unit='per_request', price_policy='paid')
    entry = '- [Document Extract](/catalog.json#offer-document_extract): Extract fields. $0.01 /request'
    listing_cases = [
        ([], 'empty'),
        ([None], 'invalid_rows'),
        ([{'id':'supplier_search', 'description':'document_extract'}], 'no_matching_identifier'),
        ([{'id':'document_extract', 'checkout_enabled':False}], 'explicitly_unavailable'),
        ([{'id':'document_extract', 'status':'Local tests'}], 'explicitly_unavailable'),
        ([{'id':'document_extract', 'payable':'false'}], 'explicitly_unavailable'),
        ([{'id':'document_extract', 'mode':'review_only'}], 'explicitly_unavailable'),
        ([{'operation_id':'document_extract'}] * 2, 'multiple_matches_review_required'),
        ([dict(price, id='document_extract')], 'listed'),
        ([{'id':'other'}, dict(price, product_id='document_extract')], 'listed'),
    ]
    for offers, expected in listing_cases:
        n = len(offers)
        feed = json.dumps(dict(offers=offers, offer_count=n))
        summary = f"{n} published public offer" + ("" if n == 1 else "s") + "\n" + entry
        fixture = {**x, ('agentnet','catalog.json'):(200,'application/json',feed,''),
                   ('agentnet','llms.txt'):(200,'text/plain',summary,'')}
        outcome = first_cent(fixture)
        assert outcome['listing'] == expected, outcome
        assert bool(outcome['errors']) == (expected != 'listed'), outcome
        assert not outcome['payment_verified'] and not outcome['fulfillment_verified']
    print(len(listing_cases), 'first-cent listing cases passed')

    # A listing remains visible even if its price fails review. Preserve the output schema.
    def price_case(terms, text):
        data = json.dumps(dict(offer_count=1, offers=[dict(terms, offer_id='document_extract')]))
        outcome = first_cent({**x, ('agentnet','catalog.json'):(200,'application/json',data,''),
                              ('agentnet','llms.txt'):(200,'text/plain','1 published public offer\n'+text,'')})
        assert outcome['listing'] == 'listed'
        assert not outcome['payment_verified'] and not outcome['fulfillment_verified']
        return outcome['errors']

    other = entry.replace('document_extract', 'supplier_search')
    assert not price_case(price, entry)
    bad_terms = [{}, dict(price, price_micros=100000), dict(price, price_micros='10000'),
                 dict(price, price_micros=10000.0), dict(price, price_micros=True),
                 dict(price, currency='USD'), dict(price, billing_unit='per_page'),
                 dict(price, price_policy='free')]
    for terms in bad_terms:
        errors = price_case(terms, entry)
        assert len(errors) == 1 and 'catalog.json' in errors[0], errors
    bad_text = [other, entry.split('$')[0] + other, entry + '\n' + entry,
                entry.replace('/request', '/page'), entry.replace('0.01', '0.10') + '\n' + other,
                entry.replace('0.01', '0.011'), entry.replace('$0.01', '$0.02 or $0.01')]
    for text in bad_text:
        errors = price_case(price, text)
        assert len(errors) == 1 and 'llms.txt' in errors[0], errors
    assert check_first_cent_price(price, None) == ['document_extract price unknown in llms.txt']
    print(2 + len(bad_terms) + len(bad_text), 'first-cent advertised price cases passed')
