"""Paired E-Opt measurement. No projection, grant or student-use operation."""

import json
import subprocess
import time

from ..common import digest
from . import boundary, cold, combined, e_opt, internal, projection
from .fixture import sha
from .init_audit import source


def compare_module(tools, raw, rows, libraries, module, expected_types, guard, reverse=False,
                   include_boundaries=False, observer_output_limit=cold.DEFAULT_OUTPUT_LIMIT,
                   single_arm=None):
    """Compare one original batch plus two candidate checks with two joint checks.

    Both use independent cold invocations and the existing fallback policy.
    A failed joint shortcut pays its full cost before the separate fallback.
    Fresh-name proof checks are a common stage outside this comparison.
    """
    rows = sorted(rows, key=lambda row: row["stop"])
    opts = dict(semantic_module=module, address_space_limit=16 * 1024**3)

    def arm(variant):
        start = time.monotonic()
        attempts = []
        fallback = False

        def call(kind, request):
            guard()
            started = time.monotonic()
            try:
                mode = dict(boundaries=True) if kind == "boundaries" else dict(observation=kind)
                if kind in ("batch", "combined", "combined_full", "candidate"):
                    mode["output_limit"] = observer_output_limit
                output, cost = cold.run(tools, request, libraries, compact_stack=True, **mode, **opts)
                attempts.append(dict(kind=kind, cost=cost, output=sha(output)))
                return output, cost
            except (cold.CheckFailure, ValueError, subprocess.TimeoutExpired) as exc:
                attempts.append(dict(
                    kind=kind, error=digest(str(exc)), cost=getattr(exc, "cost", None),
                    elapsed=time.monotonic() - started,
                ))
                raise

        def check_original(output, cost, items):
            lines = output.splitlines(keepends=True)
            if len(lines) != len(items):
                raise ValueError("incomplete proof observer output")
            return [
                internal._receipt(line, cost, raw[:row["stop"]].decode(), row["name"], None, module)
                for line, row in zip(lines, items, strict=True)
            ]

        def check_candidates(output, items):
            lines = output.splitlines(keepends=True)
            if len(lines) != len(items):
                raise ValueError("incomplete candidate observer output")
            results = []
            for line, row in zip(lines, items, strict=True):
                if not line.startswith("CANDIDATE ") or not line.endswith("\n"):
                    raise ValueError("unexpected candidate observer output")
                obs = json.loads(line[10:])
                if obs["name"].split(".")[-1] != row["name"].split(".")[-1]:
                    raise ValueError("candidate name drift")
                local = dict(row, offsets=[row["start"], row["stop"]], key=row["declaration"])
                syntax = boundary.reconcile(raw, local, {row["stop"]: row["outer"]})
                local["name"] = obs["name"]
                known_type = expected_types.get(row["declaration"])
                features = projection.features(
                    raw, dict(local_receipt=local, syntax=syntax), obs,
                    known_type or digest(obs["type"]),
                )
                results.append(dict(
                    output=sha(line), qualified=obs["name"], features=features,
                    prior_compiled_type=known_type is not None,
                ))
            return results

        errors = (cold.CheckFailure, ValueError, AssertionError, subprocess.TimeoutExpired)

        def original(items):
            if len(items) > 32:
                return [
                    result
                    for start in range(0, len(items), 32)
                    for result in original(items[start:start + 32])
                ]
            request = ",".join(f'{row["stop"]}:{row["name"]}' for row in items)
            try:
                output, cost = call("batch", request + "\n" + raw[:items[-1]["stop"]].decode())
                return check_original(output, cost, items)
            except errors:
                result = []
                for row in items:
                    guard()
                    text, name = source(raw, row, False)
                    started = time.monotonic()
                    try:
                        receipt = internal.inspect(tools, text, name, libraries, **opts)
                        attempts.append(dict(kind="individual", cost=receipt["cost"], output=receipt["output"]))
                        result.append(receipt)
                    except errors as exc:
                        error = digest(str(exc))
                        attempts.append(dict(kind="individual", error=error, cost=getattr(exc, "cost", None),
                                             elapsed=time.monotonic() - started))
                        result.append(dict(error=error))
                return result

        def candidates(items):
            request = ",".join(str(row["stop"]) for row in items)
            request += "\n" + raw[:items[-1]["stop"]].decode()
            try:
                a, _ = call("candidate", request)
                b, _ = call("candidate", request)
                if a != b:
                    raise ValueError("candidate observer is not repeatable")
                return check_candidates(a, items)
            except errors as exc:
                if len(items) == 1:
                    return [dict(error=digest(str(exc)))]
                split = len(items) // 2
                return candidates(items[:split]) + candidates(items[split:])

        def check_boundaries(output):
            spans = boundary.parse(raw[:rows[-1]["stop"]], output)
            for row in rows:
                local = dict(row, offsets=[row["start"], row["stop"]], key=row["declaration"])
                boundary.reconcile(raw, local, spans)
                if spans[row["stop"]] != row["outer"]:
                    raise ValueError("outer boundary drift")
            return dict(output=sha(output), boundary_count=len(spans))

        boundary_result = None
        if variant == "combined":
            request = ",".join(f'{row["stop"]}:{row["name"]}' for row in rows)
            request += "\n" + raw[:rows[-1]["stop"]].decode()
            try:
                mode = "combined_full" if include_boundaries else "combined"
                a, ac = call(mode, request)
                b, _ = call(mode, request)
                if a != b:
                    raise ValueError("combined observer is not repeatable")
                if include_boundaries:
                    proof, candidate, boundaries = combined.split_full_output(a, len(rows))
                    boundary_result = check_boundaries(boundaries)
                else:
                    proof, candidate = combined.split_output(a, len(rows))
                proof_results = check_original(proof, ac, rows)
                candidate_results = check_candidates(candidate, rows)
                if any(p["qualified"] != c["qualified"] for p, c in zip(proof_results, candidate_results, strict=True)):
                    raise ValueError("proof/candidate owner drift")
            except errors as exc:
                fallback = True
                attempts.append(dict(kind="combined_fallback", reason=digest(str(exc)), cost=None))
        if variant == "separate" or fallback:
            if include_boundaries:
                try:
                    output, _ = call("boundaries", raw[:rows[-1]["stop"]].decode())
                    boundary_result = check_boundaries(output)
                except errors as exc:
                    boundary_result = dict(error=digest(str(exc)))
            proof_results = original(rows)
            candidate_results = candidates(rows)
        return dict(variant=variant, wall=time.monotonic() - start, attempts=attempts,
                    fallback=fallback, proof=proof_results, candidate=candidate_results, boundaries=boundary_result,
                    **e_opt.measured_call_costs([a["cost"] for a in attempts if a["kind"] != "combined_fallback"]))

    if single_arm is not None:
        if single_arm not in ("separate", "combined"):
            raise ValueError("unknown observer arm")
        return arm(single_arm)

    rounds = []
    order = ["combined", "separate"] if reverse else ["separate", "combined"]
    for _ in range(2):
        arms = {variant: arm(variant) for variant in order}
        rounds.append(dict(arms=arms, **compare_arms(arms["separate"], arms["combined"], include_boundaries)))
        order.reverse()
    return rounds


def compare_arms(a, b, include_boundaries=False):
    """Compare independently scheduled observer arms at the same receipt boundary."""
    proof = [e_opt.same_replay(p, q) for p, q in zip(a["proof"], b["proof"], strict=True)]
    candidate = [
        "unresolved" if "error" in p or "error" in q else "match" if p == q else "disagree"
        for p, q in zip(a["candidate"], b["candidate"], strict=True)
    ]
    boundary_comparison = None
    if include_boundaries:
        x, y = a["boundaries"], b["boundaries"]
        boundary_comparison = (
            "unresolved" if not x or not y or "error" in x or "error" in y
            else "match" if x == y else "disagree"
        )
    return dict(proof=proof, candidate=candidate, boundaries=boundary_comparison)
