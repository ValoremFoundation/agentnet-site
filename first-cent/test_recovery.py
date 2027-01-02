"""Fixed fixtures only. No provider access, order execution or production evidence."""
import json
import unittest

from check_recovery import compare, expected


def encode(rows):
    return '\n'.join(json.dumps(r) for r in rows).encode()


class RecoveryTest(unittest.TestCase):
    def test_review_and_repeat(self):
        rows = list(expected())
        self.assertEqual([r['kind'] for r in rows[:12]], [
            'review', 'authorize', 'settled', 'response_lost', 'restart',
            'duplicate_rejected', 'delivery_interrupted', 'recover',
            'delivered', 'receipt', 'retrieved', 'reconciled'])
        self.assertEqual([r['kind'] for r in rows[12:]],
                         ['review', 'authorize', 'settled', 'delivered',
                          'receipt', 'retrieved', 'reconciled'])
        result = compare(encode(rows))
        self.assertFalse(result['payment_verified'])
        self.assertFalse(result['runtime_verified'])

    def test_no_missing_replayed_or_reordered_event(self):
        rows = list(expected())
        for i, row in enumerate(rows):
            with self.assertRaises(ValueError):
                compare(encode(rows[:i] + rows[i+1:]))
            with self.assertRaises(ValueError):
                compare(encode(rows[:i] + [row] + rows[i:]))
            if i:
                with self.assertRaises(ValueError):
                    compare(encode(rows[:i-1] + [row, rows[i-1]] + rows[i+1:]))

    def test_cross_order_and_terms_drift(self):
        for index, changes in [
            (0, dict(due_atomic='10000')), (1, dict(decimals=6.0)),
            (1, dict(network='other')), (1, dict(asset='other')),
            (1, dict(atomic='10001')), (2, dict(auth='auth2')),
            (8, dict(total='0.01')), (8, dict(reference='other')),
            (10, dict(receipt='receipt2')), (11, dict(atomic='0')),
            (13, dict(auth='auth1')), (14, dict(settlement='settle1')),
            (17, dict(receipt='receipt1')), (18, dict(order='demo1')),
            (18, dict(extra='unexpected'))]:
            rows = list(expected())
            rows[index].update(changes)
            with self.assertRaises(ValueError):
                compare(encode(rows))

    def test_duplicate_key(self):
        with self.assertRaises(ValueError):
            compare(encode(expected()).replace(b'{', b'{"kind":"other",', 1))
