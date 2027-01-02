"""Read-only public release comparison. Local by default. No checkout calls."""
import argparse
from functools import lru_cache
import hashlib
import json
from check_routes import ROOT, ORIGIN, DEST, fetch, local_get, public_get

PATHS = ('/', '/market/', '/market/document_extract.html', '/market/orders.html',
         '/market/playground.html', '/market/partners.html', '/market/workspace.html',
         '/market/languages.html', '/market/check-es.html', '/market/check-ar.html',
         '/market/market.css', '/market/locale.js', '/market/orders.js',
         '/market/playground.js', '/explore/catalog.js', '/explore/checker.js',
         '/explore/en/index.html', '/first-cent/', '/sitemap.xml',
         # The operation page needs its selector script. The invoice entry
         # page can lag behind the batch checker even when the tool is current.
         '/market/operation.html?id=document_extract', '/market/operation.js',
         '/market/accounts-payable.html',
         '/market/playground.html?offer=document_extract',
         '/agentnet-catalog.json', '/.well-known/agentnet-catalog.json')

# Guide metadata and directory assets are a separate deployable surface.
# A SPA fallback with status 200 is not a discoverable connector.
DISCOVERY_PATHS = ('/docs/', '/docs/docs.js', '/docs/docs.css',
                   '/docs/server.json', '/docs/operations.json',
                   '/.well-known/ai-catalog.json', '/directories/')
PATHS += DISCOVERY_PATHS

# A healthy landing page does not prove its downstream free tools or the
# commercial evidence page were deployed. Sample their actual dependencies.
CONVERSION_PATHS = ('/market/tools.html', '/market/tools.js', '/market/logic.js',
                    '/market/partners.js', '/market/workspace.js',
                    '/market/network.html')
PATHS += CONVERSION_PATHS

# Keep the default public comparison small. The full set is opt-in.
PATHS += ('/market/guide-en.html', '/market/guide-ar.html', '/market/guide.js',
          '/explore/app.js', '/explore/sourcing.js', '/explore/style.css',
          '/first-cent/launch.js', '/first-cent/launch.css')

def release_paths(full):
    if not full:
        return PATHS
    paths = set(PATHS)
    for folder, pattern in [('market','*.html'), ('market','*.js'), ('explore','*/index.html')]:
        for file in (ROOT/folder).glob(pattern):
            paths.add('/'+file.relative_to(ROOT).as_posix())
    paths.discard('/market/index.html')
    return sorted(paths)

def fingerprint(text):
    return hashlib.sha256(text.replace('\r\n','\n').encode()).hexdigest()

def check(host, path, reader):
    expected=fingerprint(local_get(host+path)[2])
    result=fetch(host+path,reader)
    row=dict(host=host,path=path,expected=expected)
    if isinstance(result,str):
        return dict(row,status=result)
    final,body=result
    actual=fingerprint(body)
    return dict(row,final=final,actual=actual,status='PASS' if expected==actual else 'FAIL content mismatch')

def run(public, full):
    reader=lru_cache(maxsize=512)(public_get if public else local_get)
    rows=[check(host,path,reader) for host in (DEST,ORIGIN) for path in release_paths(full)]
    if not public:
        for mock,reason in [
            (lambda url:(301,DEST+'/',''),'FAIL unexpected destination'),
            (lambda url:(200,'','<html>SPA</html>'),'FAIL content mismatch'),
            (lambda url:(503,'',''),'UNKNOWN access'),
            (lambda url:(301,'https://example.invalid/market/',''),'FAIL unexpected destination')]:
            assert check(ORIGIN,'/market/',mock)['status']==reason
    if not public:
        def canonical(url):
            return (301, DEST + url[len(ORIGIN):], '') if url.startswith(ORIGIN) else local_get(url)

        for path in (p for p in PATHS if '?' in p):
            assert check(ORIGIN, path, canonical)['status'] == 'PASS'
            for wrong in (path.split('?')[0], path.replace('document_extract', 'supplier_search')):
                assert check(ORIGIN, path, lambda url: (301, DEST + wrong, ''))['status'] == 'FAIL unexpected destination'
        # Detect a partial rollout in the default sample, without --full.
        entry = '/market/accounts-payable.html'
        selector = '/market/operation.js'
        assert {entry, selector} <= set(release_paths(False))

        def partial_release(url):
            if url == DEST + selector:
                return 404, '', ''
            if url == DEST + entry:
                return 200, '', local_get(url)[2].replace('#batch', '#checkout')
            return canonical(url)

        for host in (ORIGIN, DEST):
            assert check(host, entry, partial_release)['status'] == 'FAIL content mismatch'
            assert check(host, selector, partial_release)['status'] == 'FAIL HTTP 404'
            assert check(host, '/explore/checker.js', partial_release)['status'] == 'PASS'
        # The public guide can fail independently of a functioning preview.
        # Test the default sample as well as the full comparison.
        assert set(DISCOVERY_PATHS) <= set(release_paths(False))
        def partial_discovery(url):
            if url == ORIGIN + '/.well-known/ai-catalog.json':
                return 403, '', ''
            if url.startswith(DEST) and url[len(DEST):] in DISCOVERY_PATHS:
                return 200, '', '<html>Generic app shell</html>'
            return canonical(url)

        for host in (ORIGIN, DEST):
            for path in DISCOVERY_PATHS:
                status = check(host, path, partial_discovery)['status']
                expected = ('UNKNOWN access' if host == ORIGIN
                            and path == '/.well-known/ai-catalog.json'
                            else 'FAIL content mismatch')
                assert status == expected, (host, path, status)
            assert check(host, '/explore/checker.js', partial_discovery)['status'] == 'PASS'
        # The reviewed calculator and network source can lag independently.
        # Exercise real release files rather than a fabricated successful response.
        assert set(CONVERSION_PATHS) <= set(release_paths(False))
        def partial_conversion(url):
            if url == DEST + '/market/logic.js':
                return 200, '', '/* prior calculator release */'
            if url == DEST + '/market/network.html':
                return 200, '', '<html>Old network report</html>'
            if url == DEST + '/market/tools.js':
                return 404, '', ''
            if url == DEST + '/market/partners.js':
                return 503, '', ''
            return canonical(url)

        for host in (ORIGIN, DEST):
            for path, status in (
                    ('/market/logic.js', 'FAIL content mismatch'),
                    ('/market/network.html', 'FAIL content mismatch'),
                    ('/market/tools.js', 'FAIL HTTP 404'),
                    ('/market/partners.js', 'UNKNOWN access'),
                    ('/market/tools.html', 'PASS'),
                    ('/market/workspace.js', 'PASS'),
                    ('/first-cent/', 'PASS')):
                assert check(host, path, partial_conversion)['status'] == status, (host, path, status)
        full_paths=set(release_paths(True))
        assert set(PATHS)<=full_paths
        assert sum(p.startswith('/market/guide-') for p in full_paths)==20
        assert sum(p.startswith('/market/check-') for p in full_paths)==20
        assert sum(p.endswith('/index.html') and p.startswith('/explore/') for p in full_paths)==6
    print(json.dumps(dict(full=full,mode='public_get' if public else 'local_files',
          payment_verified=False,comparisons=rows),indent=2))
    return 1 if any(r['status'].startswith('FAIL') for r in rows) else 2 if any(
        r['status'].startswith('UNKNOWN') for r in rows) else 0

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--public',action='store_true')
    parser.add_argument('--full',action='store_true',help='Include all market pages and all explorer languages')
    args=parser.parse_args()
    raise SystemExit(run(args.public,args.full))
