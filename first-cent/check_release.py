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
         '/explore/en/index.html', '/first-cent/', '/sitemap.xml', '/llms.txt')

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
