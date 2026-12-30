"""Check static preview routes. No browser, document submission or purchase.

python first-cent/check_routes.py            # local files and redirect regressions
python first-cent/check_routes.py --public   # bounded HTTPS GETs, no JS execution
Exit 0 means the review pages resolved, 1 a mismatch, 2 unavailable evidence.
Use test_launch.py separately for interactivity. Neither test proves a sale.
"""
import argparse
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


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None  # validate every hop before following it


def public_get(url):
    try:
        with build_opener(NoRedirect).open(url, timeout=6) as response:
            body = response.read(512001)
            if len(body) > 512000:
                raise OSError('response too large')
            return response.status, '', body.decode('utf-8')
    except HTTPError as error:
        with error:
            return error.code, error.headers.get('Location', ''), ''


class Review(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = {}
        self.links = []
        self.snapshot = []
        self.terms = []
        self.depth = 0
        self.text = []
        self.recording = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids[a['id']] = a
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


def inspect(path, get):
    target = ORIGIN + path
    expected = urlsplit(target)
    for _ in range(4):
        parsed = urlsplit(target)
        if (parsed.scheme != 'https' or parsed.netloc not in {urlsplit(ORIGIN).netloc, urlsplit(DEST).netloc}
                or parsed.query or parsed.path.removesuffix('index.html') != expected.path.removesuffix('index.html')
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
    return 'PASS static review'


def local_get(url):
    path = urlsplit(url).path
    file = ROOT / path.lstrip('/')
    if path.endswith('/'):
        file = file / 'index.html'
    return 200, '', file.read_text(encoding='utf8')


def regressions():
    def redirect(url):
        if url.startswith(ORIGIN + '/'):
            return 301, DEST + urlsplit(url).path, ''
        return local_get(url)

    def unavailable(url):
        raise TimeoutError()

    def price_drift(url):
        body = local_get(url)[2]
        return 200, '', body.replace('10000', '20000').replace('0.00 USDC', '0.01 USDC')

    cases = [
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
    results = [inspect(path, public_get if args.public else local_get) for path in ROUTES]
    for path, result in zip(ROUTES, results):
        print(path, result)
    if any(result.startswith('FAIL') for result in results):
        raise SystemExit(1)
    if any(result.startswith('UNKNOWN') for result in results):
        raise SystemExit(2)
