"""Offline negative controls for the two-repository preview check."""
import unittest
from unittest.mock import patch

from check_pair import HERE, read_example, same, verify
from test_recovery import RecoveryTest  # Run in the existing offline preview job.


class PairTest(unittest.TestCase):
    def test_built_example(self):
        _, result = read_example((HERE / 'index.html').read_text(encoding='utf8'))
        self.assertIs(result['checkout_enabled'], False)

    def test_html_drift(self):
        html = (HERE / 'index.html').read_text(encoding='utf8')
        for before, after in [
            ('%22agentnet.checkout%22', '%22agentnet.purchase%22'),
            ('"offer":"document_extract"', '"offer":"other"'),
            ('&quot;10000&quot;', '&quot;10001&quot;'),
            ('&quot;paid&quot;: false', '&quot;paid&quot;: 0'),
            ('&quot;due_now_atomic&quot;: &quot;0&quot;', '&quot;due_now_atomic&quot;: &quot;1&quot;'),
            ('/explore/en/#checkout', '/#checkout'),
        ]:
            with self.subTest(edit=before):
                self.assertIn(before, html)
                with self.assertRaises(ValueError):
                    read_example(html.replace(before, after))

    def test_no_execution_if_download_changes(self):
        html = (HERE / 'index.html').read_text(encoding='utf8')
        with patch('check_pair.run') as run, patch('pathlib.Path.read_text',
                return_value=html.replace('review.jsonl', 'other.jsonl')):
            with self.assertRaises(ValueError):
                verify(HERE)
            run.assert_not_called()

    def test_field_types(self):
        with self.assertRaises(ValueError):
            same({'submitted': False}, {'submitted': 0}, 'wrong type')


if __name__ == '__main__':
    unittest.main()
