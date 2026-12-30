"""Read-only public release comparison. Local by default. No checkout calls."""
import argparse
from functools import lru_cache
import hashlib
import json
from check_routes import ORIGIN, DEST, fetch, local_get, public_get

PATHS = ('/', '/market/', '/market/document_extract.html', '/market/orders.html',
         '/market/playground.html', '/market/partners.html', '/market/workspace.html',
         '/market/languages.html', '/market/check-es.html', '/market/check-ar.html',
         '/market/market.css', '/market/locale.js', '/market/orders.js',
         '/market/playground.js', '/explore/catalog.js', '/explore/checker.js',
         '/explore/en/index.html', '/first-cent/', '/sitemap.xml', '/llms.txt')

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

def run(public):
    reader=lru_cache(maxsize=100)(public_get if public else local_get)
    rows=[check(host,path,reader) for host in (DEST,ORIGIN) for path in PATHS]
    if not public:
        for mock,reason in [
            (lambda url:(301,DEST+'/',''),'FAIL unexpected destination'),
            (lambda url:(200,'','<html>SPA</html>'),'FAIL content mismatch'),
            (lambda url:(503,'',''),'UNKNOWN access'),
            (lambda url:(301,'https://example.invalid/market/',''),'FAIL unexpected destination')]:
            assert check(ORIGIN,'/market/',mock)['status']==reason
    print(json.dumps(dict(mode='public_get' if public else 'local_files',
          payment_verified=False,comparisons=rows),indent=2))
    return 1 if any(r['status'].startswith('FAIL') for r in rows) else 2 if any(
        r['status'].startswith('UNKNOWN') for r in rows) else 0

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--public',action='store_true')
    raise SystemExit(run(parser.parse_args().public))
