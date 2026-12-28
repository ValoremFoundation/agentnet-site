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
                match = re.search('(\\d+) published public offers', body)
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
    if sys.argv[1:] == ['--live']:
        keys = [(h, p) for h in ('agentnet', 'agentic') for p in ('catalog.json', 'llms.txt', 'app', 'roadmap')]
        with ThreadPoolExecutor(2) as pool:
            result = check(dict(zip(keys, pool.map(get, keys))))
        print(json.dumps(result))
        sys.exit(bool(result['errors']))
    x = {('agentnet', 'catalog.json'): (200, 'application/json', '{"offers":[],"offer_count":0}', ''), ('agentnet', 'llms.txt'): (200, 'text/plain', '0 published public offers', '')}
    if sys.argv[1:]:
        sys.exit('Usage: python3 discovery.py [--live]')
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
