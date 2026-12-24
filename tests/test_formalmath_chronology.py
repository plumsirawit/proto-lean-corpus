"""Invented blind family outcomes only."""

import unittest
from lean_corpus.track_e.formalmath_chronology import family_disposition


def origin(match, date="after-pin"):
    return dict(source_date_status=date, target_family_match=match)


class FamilyChronologyTest(unittest.TestCase):
    def test_dates_do_not_replace_family_checks(self):
        for date in ("at-or-before-pin", "after-pin"):
            for match, result in (("none", "continue"), ("dev", "label-dev"),
                                  ("chrono", "pending"), ("benchmark", "exclude"),
                                  ("unresolved", "pending")):
                with self.subTest(date=date, match=match):
                    self.assertEqual(family_disposition([origin(match, date)]), result)

    def test_all_origin_precedence(self):
        clean = origin("none", "at-or-before-pin")
        self.assertEqual(family_disposition([clean, origin("none")]), "continue")
        for mark in (origin("none", "unresolved"), origin("chrono"), origin("dev"),
                     origin("unresolved")):
            self.assertEqual(family_disposition([clean, mark]), "pending")
            for labels in ([mark, clean, origin("benchmark")], [origin("benchmark"), mark]):
                self.assertEqual(family_disposition(labels), "exclude")

    def test_failed_contract(self):
        for items in ([], [{}], [origin("unknown")], [origin("none", None)],
                      [dict(chrono="at-or-before-pin")], [dict(origin("dev"), extra=True)]):
            with self.assertRaises(ValueError):
                family_disposition(items)
