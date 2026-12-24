from hashlib import sha256
import unittest

from lean_corpus.track_e.formalmath_type_summary import summarize, verify_stream


class TypeSummary(unittest.TestCase):
    def test_canonical_commitments(self):
        def h(b):
            return sha256(b).hexdigest()
        rows = ['["α",[0,["sort","zero"]]]'.encode(), b'["x",[0,["sort","zero"]]]']
        indices = sorted(map(h, rows))
        expected = dict(type_records=2, distinct_names=2,
                        sorted_names_sha256=h('["x","α"]'.encode()),
                        sorted_row_digests_sha256=h(('["%s","%s"]' % tuple(indices)).encode()))
        for records in (rows, rows[::-1]):
            self.assertEqual(verify_stream(records + [b"[2,1,1]"], expected_modules=1,
                                           expected=expected, guard=lambda: None), 2)
        altered = rows[1].replace(b"zero", b"other")
        with self.assertRaisesRegex(ValueError, "commitment mismatch"):
            verify_stream([rows[0], altered, b"[2,1,1]"], expected_modules=1,
                          expected=expected, guard=lambda: None)
        repeated = summarize([rows[1], altered, b"[2,1,1]"], expected_modules=1, guard=lambda: None)
        self.assertEqual((repeated["rows"], repeated["distinct_names"]), (2, 1))

    def test_stop_before_output(self):
        def stop():
            raise RuntimeError("stop")
        with self.assertRaisesRegex(RuntimeError, "stop"):
            summarize([], expected_modules=1, guard=stop)
