"""Check static preview routes. No browser, document submission or purchase.

python first-cent/check_routes.py            # local files and redirect regressions
python first-cent/check_routes.py --public   # bounded HTTPS GETs, no JS execution
Exit 0 means the pages and required scripts match the local preview build,
1 means a mismatch, 2 means unavailable evidence. Run from the intended release.
Use test_launch.py separately for interactivity. Neither test proves a sale.
"""
import argparse
from functools import lru_cache
from html.parser import HTMLParser
from http.client import HTTPException
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://agentic.advalorem.io'
DEST = 'https://agentnet.advalorem.io'
LANDING = '/first-cent/'
BUYER = '/explore/en/index.html#checkout'
MCP = '/explore/en/#checkout'
ROUTES = (LANDING, BUYER, MCP)
# Terms start hidden. HTML alone cannot verify delivery of the checkout UI.
LANDING_SCRIPTS = ('/first-cent/launch.js',)
REVIEW_SCRIPTS = ('/explore/catalog.js', '/explore/app.js', '/explore/checker.js')


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None  # validate every hop before following it


def public_get(url):
    try:
        with build_opener(NoRedirect).open(url, timeout=6) as response:
            body = response.read(512001)
            if len(body) > 512000:
                raise OSError('response too large')
            path = urlsplit(url).path
            mime = response.headers.get_content_type()
            allowed = None
            if path.endswith('.js'):
                allowed = ('text/javascript', 'application/javascript', 'application/x-javascript')
            elif path.endswith('.css'):
                allowed = ('text/css',)
            elif path.endswith('.json'):
                allowed = ('application/json',)
                if path == '/docs/server.json':
                    allowed += ('application/mcp-server+json',)
            if allowed is not None and mime not in allowed:
                return 200, '', ''  # wrong content type cannot match the release
            return response.status, '', body.decode('utf-8')
    except HTTPError as error:
        with error:
            return error.code, error.headers.get('Location', ''), ''


class Review(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = {}
        self.links = []
        self.scripts = []
        self.snapshot = []
        self.terms = []
        self.depth = 0
        self.text = []
        self.recording = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids[a['id']] = a
        if tag == 'script' and 'defer' in a and a.get('src') and 'async' not in a:
            self.scripts.append(a['src'])
        if tag == 'a' and 'cta' in a.get('class', '').split():
            self.links.append(a.get('href', ''))
        if tag == 'pre' and a.get('id') == 'snapshot':
            self.recording = True
        if tag == 'div' and (self.depth or a.get('id') == 'terms'):
            self.depth += 1

    def handle_endtag(self, tag):
        if tag == 'pre':
            self.recording = False
        if tag == 'div' and self.depth:
            self.depth -= 1

    def handle_data(self, data):
        self.text.append(data.strip())
        if self.recording:
            self.snapshot.append(data)
        if self.depth:
            self.terms.append(data.strip())


def fetch(target, get):
    expected = urlsplit(target)
    for _ in range(4):
        parsed = urlsplit(target)
        path_ok = parsed.path == expected.path
        if not expected.path.endswith('.js'):
            path_ok = parsed.path.removesuffix('index.html') == expected.path.removesuffix('index.html')
        if (parsed.scheme != 'https' or parsed.netloc not in {urlsplit(ORIGIN).netloc, urlsplit(DEST).netloc}
                or parsed.query != expected.query or not path_ok
                or parsed.fragment != expected.fragment):
            return 'FAIL unexpected destination'
        try:
            status, location, body = get(parsed._replace(fragment='').geturl())
        except (OSError, HTTPException, UnicodeError):
            return 'UNKNOWN access'
        if status in (301, 302, 303, 307, 308) and location:
            # Browsers carry the original fragment unless Location supplies one.
            target = urljoin(target, location)
            if '#' not in location and parsed.fragment:
                target = urlsplit(target)._replace(fragment=parsed.fragment).geturl()
            continue
        if status in (401, 403, 429) or status >= 500:
            return 'UNKNOWN access'
        if status != 200:
            return f'FAIL HTTP {status}'
        break
    else:
        return 'FAIL redirect limit'

    return target, body


def inspect(path, get):
    response = fetch(ORIGIN + path, get)
    if isinstance(response, str):
        return response
    target, body = response
    parsed = urlsplit(target)
    page = Review()
    page.feed(body)
    page.close()
    if path == LANDING:
        if not page.links or urljoin(target, page.links[0]) != 'https://' + parsed.netloc + BUYER:
            return 'FAIL review link'
        try:
            snapshot = json.loads(''.join(page.snapshot))
        except ValueError:
            return 'FAIL malformed snapshot'
        reference = json.loads((ROOT / 'first-cent/snapshot.json').read_text('utf8'))
        if (snapshot != reference or reference['browser_path'] != MCP
                or reference['checkout_enabled'] is not False or reference['due_now_atomic'] != '0'
                or reference['payment_requirements'] is not None
                or reference['planned_price'] != {'asset': 'USDC', 'amount_atomic': '10000',
                                                   'decimals': 6, 'basis': 'per_document'}):
            return 'FAIL review snapshot'
    elif ('document' not in page.ids or page.ids.get('quick', {}).get('href') != '#checkout'
          or 'disabled' not in page.ids.get('demo', {}) or '0.01 USDC' not in page.text
          or 'Payment unavailable' not in page.terms or '0.00 USDC' not in page.terms):
        return 'FAIL review terms'
    assets = LANDING_SCRIPTS if path == LANDING else REVIEW_SCRIPTS
    scripts = [urljoin(target, src) for src in page.scripts]
    required = [urljoin(target, asset) for asset in assets]
    if [src for src in scripts if src in required] != required:
        return 'FAIL script tags or load order'
    for asset, url in zip(assets, required):
        response = fetch(url, get)
        if isinstance(response, str):
            return f'{response} for {asset}'
        expected = (ROOT / asset.lstrip('/')).read_text(encoding='utf8')
        if not expected.strip() or response[1].replace('\r\n', '\n') != expected:
            return f'FAIL script mismatch for {asset}'
    return 'PASS static review'


def local_get(url):
    path = urlsplit(url).path
    file = ROOT / path.lstrip('/')
    if path.endswith('/'):
        file = file / 'index.html'
    return 200, '', file.read_text(encoding='utf8')


def regressions():
    # Even identical bytes must not pass as JSON or CSS with HTML MIME.
    from io import BytesIO
    import sys
    from email.message import Message
    from unittest.mock import patch

    class Response(BytesIO):
        status = 200
        def __init__(self, body, mime):
            super().__init__(body)
            self.headers = Message()
            self.headers['Content-Type'] = mime

    for path, mimes in (
            ('/docs/server.json', ('application/json', 'application/mcp-server+json')),
            ('/docs/operations.json', ('application/json',)),
            ('/.well-known/ai-catalog.json', ('application/json',)),
            ('/docs/docs.css', ('text/css',)),
            ('/docs/docs.js', ('application/javascript', 'text/javascript'))):
        body = local_get(DEST + path)[2].encode()
        for mime in (*mimes, 'text/html', 'text/plain'):
            with patch.object(sys.modules[__name__], 'build_opener') as opener:
                opener.return_value.open.return_value = Response(body, mime)
                result = public_get(DEST + path)
                assert result == (200, '', body.decode() if mime in mimes else ''), (path, mime)
    print('Static discovery MIME cases passed')

    def redirect(url):
        if url.startswith(ORIGIN + '/'):
            return 301, DEST + urlsplit(url).path, ''
        return local_get(url)

    def unavailable(url):
        raise TimeoutError()

    def price_drift(url):
        body = local_get(url)[2]
        return 200, '', body.replace('10000', '20000').replace('0.00 USDC', '0.01 USDC')

    def broken_asset(response):
        def get(url):
            if url.endswith('.js'):
                return response
            return local_get(url)
        return get

    def missing_script(url):
        html = local_get(url)[2].replace('launch.js', 'missing.js').replace('checker.js', 'missing.js')
        return 200, '', html

    cases = [
        (missing_script, 'FAIL script tags'),
        (broken_asset((200, '', '<html>Early access</html>')), 'FAIL script mismatch'),
        (broken_asset((200, '', '/* old release */')), 'FAIL script mismatch'),
        (broken_asset((301, DEST + '/', '')), 'FAIL unexpected destination'),
        (broken_asset((404, '', '')), 'FAIL HTTP 404'),
        (broken_asset((503, '', '')), 'UNKNOWN'),
        (price_drift, 'FAIL review'),
        (redirect, 'PASS'),
        (lambda url: (301, DEST + '/', ''), 'FAIL unexpected destination'),
        (lambda url: (200, '', '<h1>Early access</h1>'), 'FAIL review'),
        (lambda url: (302, 'https://example.org' + urlsplit(url).path, ''), 'FAIL unexpected destination'),
        (lambda url: (302, '#other', ''), 'FAIL unexpected destination'),
        (lambda url: (302, url, ''), 'FAIL redirect limit'),
        (lambda url: (404, '', ''), 'FAIL HTTP 404'),
        (unavailable, 'UNKNOWN'),
    ]
    for get, expected in cases:
        for path in ROUTES:
            result = inspect(path, get)
            if not result.startswith(expected):
                raise SystemExit(f'{path} expected {expected}, saw {result}')
    print(f'{len(cases) * len(ROUTES)} offline routing checks passed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--public', action='store_true')
    args = parser.parse_args()
    if not args.public:
        regressions()
    # The two review URLs share scripts. Fetch each URL once per check.
    get = lru_cache(maxsize=32)(public_get if args.public else local_get)
    results = [inspect(path, get) for path in ROUTES]
    for path, result in zip(ROUTES, results):
        print(path, result)
    if any(result.startswith('FAIL') for result in results):
        raise SystemExit(1)
    if any(result.startswith('UNKNOWN') for result in results):
        raise SystemExit(2)
