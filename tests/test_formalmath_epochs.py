import unittest
from lean_corpus.track_e.formalmath_epochs import compose, digest


class JointEpochs(unittest.TestCase):
    def setUp(self):
        self.parts, self.authority = {}, {}
        for name, state, status in [("a", "active", "passed"), ("b", "pending", "awaiting_evidence")]:
            key, epoch, group = [digest([name, tag]) for tag in ("key", "epoch", "group")]
            check = dict(owner="Euler", epoch=epoch, status=status,
                         evidence=digest([epoch, key, state, group]))
            decision = dict(closed_family=group, checks=dict(withdrawal=check,
                            blind=dict(family=group, withdrawal=state)))
            receipt = dict(epoch=epoch, manifest=digest(name), expires=10)
            part = dict(decisions={key: decision}, withdrawal_epoch=epoch,
                        material_findings=0, custody=receipt)
            self.parts[name] = part
            self.authority[name] = dict(request=digest(["request", name]), receipt=receipt,
                                        findings=digest("review"), epoch=epoch, split=digest(part))

    def check(self, now=5):
        return compose(self.parts, self.authority, lambda: None, now=now)

    def test_preserves_holds_and_originals(self):
        before = digest(self.parts)
        epoch, members = self.check()
        self.assertEqual(before, digest(self.parts))
        self.assertEqual(len(members), 2)
        for name, part in self.parts.items():
            key, = part["decisions"]
            old = part["decisions"][key]["checks"]["withdrawal"]
            new = members[key]["checks"]["withdrawal"]
            self.assertEqual(new["component"], old)
            self.assertEqual(new["epoch"], epoch)
            self.assertEqual(new["status"], old["status"])

    def test_stale_and_missing(self):
        with self.assertRaises(ValueError):
            self.check(10)
        del self.parts["b"]
        with self.assertRaises(ValueError):
            self.check()

    def test_cross_request_substitution_even_after_resealing(self):
        part = self.parts["b"]
        row = next(iter(part["decisions"].values()))
        row["checks"]["withdrawal"]["epoch"] = self.parts["a"]["withdrawal_epoch"]
        self.authority["b"]["split"] = digest(part)
        with self.assertRaises(ValueError):
            self.check()
