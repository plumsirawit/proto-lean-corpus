"""Compare the three independent shadow returns against frozen private originals.

The caller loads the exact local challenge roster, never a roster supplied by
the signer. Each refresh rechecks all producer epochs, holds and key pins.
Comparison evidence alone cannot activate screening.
"""
from .formalmath_admission import digest, pin, require
from .formalmath_comparison import compare, original


def replay(roster, expected, load, refresh):
    """Load one comparison at a time and bound the entire run by the first expiry."""
    require(len(roster) == 3 and pin(expected) and digest(roster) == expected
            and all(pin(k) and pin(v) for k, v in roster.items())
            and len(set(roster.values())) == 3, "historical roster")
    last, expiry = -1, None
    actions, handles, nonces, keys = set(), set(), set(), set()
    families = 0

    def current():
        nonlocal last
        active, now = refresh()
        require(active == expected == digest(roster) and type(now) is int
                and 0 <= now and last <= now and (expiry is None or now < expiry),
                "historical comparison stale")
        last = now
        return now

    for request, challenge_pin in sorted(roster.items()):
        current()
        case = load(request)
        coverage, challenge = case["coverage"], case["challenge"]
        require(coverage["request"] == request and challenge["nonce"] not in nonces
                and handles.isdisjoint(coverage["units"]) and actions.isdisjoint(case["rows"]),
                "historical overlap or substitution")
        keys.add((challenge["key"], challenge["source_key"]))
        require(len(keys) == 1, "mixed comparison authorities")
        result = compare(**case, challenge_pin=challenge_pin,
                         refresh=lambda: (challenge_pin, current()))
        header = original.parse(case["manifest"],
                                "schema authority scope request staging policy issued expires "
                                "epoch coverage audit bytes sha256 subset generation challenge")
        end = header["expires"]
        expiry = end if expiry is None else min(expiry, end)
        current()
        handles.update(coverage["units"])
        actions.update(case["rows"])
        nonces.add(challenge["nonce"])
        families += result["families"]
        del case, coverage, challenge
    current()
    return dict(requests=3, members=len(handles), actions=len(actions),
                request_families=families, admitted=0, activated=False)
