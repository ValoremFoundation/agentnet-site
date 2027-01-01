"""Compare a local, sanitized V10.9 AN-0001 projection. No backend calls."""
import argparse
import hashlib
import json
from pathlib import Path


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError('duplicate field')
    return dict(pairs)


def expected():
    # Fixed aliases from the synthetic contract. Never accept transaction IDs.
    for i in (1, 2):
        order = f'demo{i}'
        auth = f'auth{i}'
        payment = dict(settlement=f'settle{i}')
        receipt = dict(receipt=f'receipt{i}', **payment)
        yield dict(order=order, kind='review', due_atomic='0')
        yield dict(order=order, kind='authorize', auth=auth, document='AN-0001',
                   network='eip155:8453', asset='USDC', decimals=6, atomic='10000')
        yield dict(order=order, kind='settled', auth=auth, **payment)
        if i == 1:
            for kind in ('response_lost', 'restart', 'duplicate_rejected',
                         'delivery_interrupted', 'recover'):
                yield dict(order=order, kind=kind)
        yield dict(order=order, kind='delivered', reference='AN-0001',
                   total='1250.00', currency='USD')
        for kind in ('receipt', 'retrieved'):
            yield dict(order=order, kind=kind, **receipt)
        yield dict(order=order, kind='reconciled', atomic='10000', **payment)


def compare(raw):
    lines = raw.decode('utf-8-sig').splitlines()
    if len(lines) != 19:
        raise ValueError('expected 19 events')
    for index, (line, target) in enumerate(zip(lines, expected(), strict=True), 1):
        try:
            row = json.loads(line, object_pairs_hook=unique)
            if (type(row) is not dict or row != target
                    or any(type(row[k]) is not type(v) for k, v in target.items())):
                raise ValueError()
        except (ValueError, RecursionError):
            raise ValueError(f'check event {index} ({target["kind"]})') from None
    return dict(scope='synthetic_projection_only', events=19, orders=2,
                trace_sha256=hashlib.sha256(raw).hexdigest(),
                runtime_verified=False, payment_verified=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trace', type=Path)
    args = parser.parse_args()
    try:
        with args.trace.open('rb') as stream:
            raw = stream.read(65537)
        if len(raw) > 65536:
            raise ValueError('oversize')
        result = compare(raw)
    except (OSError, UnicodeError):
        parser.exit(2, 'Unreadable synthetic projection. Use local UTF-8 JSONL.\n')
    except ValueError as error:
        parser.exit(1, f'Synthetic mismatch: {error}\n')
    print(json.dumps(result))
