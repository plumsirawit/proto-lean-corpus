"""Generated data only. Exercise response assembly against a full prospective audit."""
from copy import deepcopy
import io
import json
import unittest

import test_formalmath_prospective as fixture
from lean_corpus.track_e import formalmath_euler_response as response
from lean_corpus.track_e import formalmath_prospective as audit
from lean_corpus.track_e.formalmath_admission import digest, frame
from lean_corpus.track_e.formalmath_audit_draw import REQUIRED


class Response(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        case = fixture.Prospective()
        cls.addClassCleanup(case.doCleanups)
        case.setUp()
        f = case.f
        bindings = {h: [h, family] for h, family in f.partition.items()}
        policy = [digest("base"), digest("software"), digest(f.reference), digest("comparator")]
        status = dict(policy=response.policy(*policy), generation=2, issued=20, expires=80,
                      request=f.roster["request"], staging=digest(3), registry=digest(4),
                      statuses=f.graph["statuses"])
        status["epoch"] = response.epoch(status)
        f.roster.update(policy=status["policy"], epoch=status["epoch"])
        plan = dict(authority=response.AUTHORITY, namespace=response.NAMESPACE, binding=digest(5),
                    bindings=bindings, status=status, policy_inputs=policy,
                    roster=digest(f.roster), trust=digest(6), expires=60)
        inputs = {k: digest(k) for k in REQUIRED}
        inputs.update(coverage=digest(f.graph), evidence=digest(f.features),
                      decisions=digest(f.outcomes), reference=digest(f.reference),
                      policy=status["policy"], epoch=status["epoch"])
        frozen = audit.prepare(inputs, f.graph, f.features, f.outcomes, f.reference, guard=lambda: None)
        data, result, subset = audit.review(
            case.root, inputs, f.graph, f.roster, bindings, f.features, f.outcomes, f.reference,
            binding=plan["binding"], roster_pin=plan["roster"], bindings_pin=digest(bindings),
            freeze_pin=digest(frozen), key=case.key, guard=lambda: None,
            open_stream=lambda n: io.BytesIO(case.lines[n] * f.reference[n]["rows"]))
        cls.payload = dict(plan=plan, frozen=frozen, data=data, **{
            k: json.loads((case.root / (k + ".json")).read_bytes())
            for k in ("seed", "sample", "checked")})
        cls.expected = dict(subset=subset, audit_pin=digest(result))

    def assemble(self, *, times=(30, 30), **changes):
        args = dict(self.payload, **changes)
        return response.assemble(**args, plan_pin=digest(args["plan"]),
                                 checked_pin=digest(args["checked"]), clock=iter(times).__next__,
                                 guard=lambda: None)

    def test_exact_manifest(self):
        raw = self.assemble()
        doc = json.loads(raw)
        self.assertEqual(raw, frame(doc))
        self.assertEqual(self.expected, {k: doc[k] for k in self.expected})
        self.assertEqual((doc["issued"], doc["expires"]), (30, 60))

    def test_wrong_clock(self):
        for times in [(19,), (60,), (30, 29), (30, 60)]:
            with self.subTest(times=times), self.assertRaises(ValueError):
                self.assemble(times=times)

    def test_reject_drift_even_with_updated_outer_pins(self):
        for key, field, value in [
            ("plan", "binding", digest("other")), ("plan", "authority", "other"),
            ("plan", "expires", 81), ("plan", "expires", True),
            ("seed", "seed", digest("other")), ("sample", "uniform", []),
            ("checked", "subset", digest([])), ("checked", "channels", {}),
            ("checked", "audit", {}), ("frozen", "per_bucket", 2),
        ]:
            with self.subTest(key=key, field=field), self.assertRaises(ValueError):
                self.assemble(**{key: dict(self.payload[key], **{field: value})})
        with self.assertRaises(ValueError):
            self.assemble(data=self.payload["data"].replace(b"pending", b"continue"))

    def test_no_split_local_family(self):
        plan, checked = deepcopy((self.payload["plan"], self.payload["checked"]))
        first, *_, last = plan["bindings"].values()
        last[1] = first[1]
        checked["scope"]["bindings"] = digest(plan["bindings"])
        with self.assertRaisesRegex(ValueError, "split local family"):
            self.assemble(plan=plan, checked=checked)
