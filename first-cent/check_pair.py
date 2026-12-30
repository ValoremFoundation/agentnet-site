"""Compare the built playground with a trusted, reviewed AgentNet checkout.

From agentnet-site run: python first-cent/check_pair.py ../agentnet
Use the AgentNet revision linked from the playground. This runs its local
Python examples over stdio. No document, wallet, credentials or URL required.
"""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import unquote_to_bytes

HERE = Path(__file__).resolve().parent
OFFER = 'document_extract'
REQUEST = {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/call',
           'params': {'name': 'agentnet.checkout', 'arguments': {'offer': OFFER}}}
SEQUENCE = [
    {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize',
     'params': {'protocolVersion': '2025-06-18', 'capabilities': {},
                'clientInfo': {'name': 'first-cent-review', 'version': '1'}}},
    {'jsonrpc': '2.0', 'method': 'notifications/initialized'},
    REQUEST,
]


def same(actual, expected, label):
    # JSON booleans and numbers must remain distinct, including false and 0.
    if json.dumps(actual, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise ValueError(label)


class Playground(HTMLParser):
    def __init__(self):
        super().__init__()
        self.downloads = []
        self.blocks = {'payload': [], 'snapshot': []}
        self.active = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'a' and a.get('download') == 'review.jsonl':
            self.downloads.append(a['href'])
        if (tag, a.get('id')) in [('textarea', 'payload'), ('pre', 'snapshot')]:
            self.active = a['id']
            self.blocks[self.active].append('')

    def handle_data(self, data):
        if self.active:
            self.blocks[self.active][-1] += data

    def handle_endtag(self, tag):
        if tag in ('textarea', 'pre'):
            self.active = None


def read_example(html):
    page = Playground()
    page.feed(html)
    page.close()
    download, = page.downloads
    payload, = page.blocks['payload']
    snapshot, = page.blocks['snapshot']
    scheme, _, data = download.partition(',')
    same(scheme, 'data:application/octet-stream', 'download format')
    replay = unquote_to_bytes(data).decode('utf8').replace('\r\n', '\n')
    same(replay, (HERE / 'review.jsonl').read_text(encoding='utf8'), 'download drift')
    same([json.loads(line) for line in replay.splitlines()], SEQUENCE, 'unexpected MCP sequence')
    same(json.loads(payload), REQUEST, 'playground request drift')
    result = json.loads(snapshot)
    same(result, json.loads((HERE / 'snapshot.json').read_text(encoding='utf8')), 'recording drift')
    same(result['mode'], 'review_only', 'review mode changed')
    same(result['due_now_atomic'], '0', 'amount due changed')
    same(result['payment_requirements'], None, 'payment requirements present')
    for key in ('paid', 'submitted', 'checkout_enabled', 'accepts_documents_over_mcp'):
        same(result[key], False, 'unexpected state for ' + key)
    return replay, result


def run(repo, *args, stdin=''):
    process = subprocess.run([sys.executable, '-E', '-s', '-B', '-X', 'utf8', *args], cwd=repo,
                             input=stdin, capture_output=True, encoding='utf8', timeout=15)
    if process.returncode:
        raise ValueError('local example failed: ' + args[0])
    return process.stdout


def verify(repo):
    replay, recorded = read_example((HERE / 'index.html').read_text(encoding='utf8'))
    # Check the release state before replaying the fixed, offer-only request.
    contract = json.loads((repo / 'catalog/document-review.json').read_text(encoding='utf8'))
    same(contract['checkout_enabled'], False, 'checkout scope changed')
    same(contract['operation'], OFFER, 'offer changed')
    same(contract['preview_charge'], 0, 'preview charge changed')
    same(contract['planned_price'], {'asset': 'USDC', 'amount_atomic': '10000',
                                     'decimals': 6, 'basis': 'per_document'}, 'price changed')
    direct = json.loads(run(repo, 'review_checkout.py'))
    same(direct, recorded, 'direct checkout differs from recording')
    same(direct['browser_path'], '/explore/en/#checkout', 'review destination changed')
    init, reply = map(json.loads, run(repo, 'pilots/server.py', stdin=replay).splitlines())
    same(init['id'], 1, 'initialization ID')
    same(init['result']['protocolVersion'], SEQUENCE[0]['params']['protocolVersion'], 'protocol drift')
    same(reply['id'], 2, 'checkout ID')
    if 'error' in reply or reply['result'].get('isError'):
        raise ValueError('MCP replay failed')
    block, = reply['result']['content']
    same(block['type'], 'text', 'result type')
    same(json.loads(block['text']), recorded, 'downloaded replay differs from recording')
    for term in ('invoice', 'factura', 'fatura', 'facture', 'Rechnung', '发票'):
        same(json.loads(run(repo, 'review_checkout.py', '--discover', term)), recorded,
             'discovery drift for ' + term)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('agentnet', type=Path, help='Trusted local AgentNet repository root')
    try:
        verify(parser.parse_args().agentnet.resolve())
    except (OSError, subprocess.TimeoutExpired):
        parser.exit(2, 'Unavailable checkout, input file or process. Review incomplete.\n')
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        parser.exit(1, f'Preview mismatch: {error}\n')
    print('PASS local preview only: download, direct checkout and six discovery terms match the site.')
