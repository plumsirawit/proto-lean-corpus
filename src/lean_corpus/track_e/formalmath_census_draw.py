"""Custody-only reconciliation of a historical, independently checked census.

Keep one private directory per authenticated request. A uniform sample is
recorded separately from the all-family control population. Reconcile every
member against the full comparator receipt, including all rejected families.
This cannot substitute for genealogy, role checks or a current admission.
"""
import fcntl
import json
import os
from pathlib import Path
import random
import secrets

from .formalmath_admission import pin, require
from .formalmath_queue import digest, seal, wire
from .formalmath_reference_audit import CHANNELS
from .formalmath_withdrawals import RANK


PINS = {"request", "policy", "epoch", "profile", "projection", "features", "manifest",
        "expected", "subset", "reference", "software", "comparator", "census", "decisions"}


def _reserve(root, frozen, guard):
    require(root.is_dir() and not root.is_symlink() and root.stat().st_uid == os.getuid()
            and root.stat().st_mode & 0o077 == 0, "private draw directory")
    fd = os.open(root, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        guard()
        seal(root / "freeze.json", frozen)
        os.fsync(fd)
        guard()
        anchor = digest(frozen)
        reserved, seed, sample = [root / n for n in ("reserved.json", "seed.json", "sample.json")]
        fresh = not os.path.lexists(reserved)
        require(not fresh or not any(map(os.path.lexists, (seed, sample))), "orphaned draw")
        seal(reserved, dict(freeze=anchor))
        if fresh:
            os.fsync(fd)
            guard()
            seal(seed, dict(freeze=anchor, seed=secrets.token_hex(32)))
            os.fsync(fd)
        require(seed.is_file() and not seed.is_symlink(), "lost seed")
        raw = seed.read_bytes()
        value = json.loads(raw)["seed"]
        require(pin(value) and wire(dict(freeze=anchor, seed=value)) == raw, "seed drift")
        passing = frozen["passing"]
        uniform = random.Random(int(value, 16)).sample(passing, min(300, len(passing)))
        guard()
        seal(sample, dict(freeze=anchor, seed_pin=digest(value), uniform=uniform,
                          targeted_census=sorted(frozen["families"])))
        os.fsync(fd)
        return uniform
    finally:
        os.close(fd)


def reconcile(directory, inputs, bindings, states, outcomes, *, guard):
    """The launcher pins the census and channels, and authenticates inputs.

    Freeze the original passing set independently per request. Then check
    sampled families first and all remaining families without replacement.
    The historical library channels alone cannot disqualify a member.
    """
    guard()
    require(inputs.keys() == PINS and all(map(pin, inputs.values())), "census bindings")
    require(bindings and bindings.keys() == states.keys() and outcomes.keys() == CHANNELS.keys()
            and all(row.keys() == bindings.keys() for row in outcomes.values())
            and digest(outcomes) == inputs["decisions"], "census coverage")
    groups = {}
    for h, pair in sorted(bindings.items()):
        require(pin(h) and type(pair) is list and len(pair) == 2 and all(map(pin, pair))
                and states[h] in RANK, "census member")
        groups.setdefault(pair[1], []).append(h)
    records, passing, accepted = [], [], []
    for j, (g, handles) in enumerate(sorted(groups.items())):
        if j % 128 == 0:
            guard()
        status = max((states[h] for h in handles), key=RANK.get)
        clear = status == "active"
        for name, row in outcomes.items():
            for h in handles:
                triple = row[h]
                require(type(triple) is list and len(triple) == 3
                        and all(type(x) is bool for x in triple), "census flags")
                if name not in ("math_types", "math_surface") and any(triple):
                    clear = False
        if clear:
            passing.append(g)
            accepted.extend(handles)
        records.append(dict(family=g, members=[dict(handle=h, binding=bindings[h][0], family=g)
                                               for h in handles], withdrawal=status,
                            disposition="continue" if clear else "pending"))
    require(digest(records) == inputs["expected"] and digest(sorted(accepted)) == inputs["subset"],
            "historical commitment")
    root = Path(directory)
    frozen = dict(schema="euler-historical-census-v1", inputs=dict(inputs),
                  families=groups, passing=passing, limit=300, targeted="all")
    uniform = _reserve(root, frozen, guard)
    selected = set(uniform)
    proposed = set(passing)
    require(len(selected) == len(uniform) == min(len(passing), 300) and selected <= proposed,
            "uniform coverage")
    veto = set(CHANNELS) - {"math_surface", "math_types"}
    checked = set()
    for i, g in enumerate(uniform + sorted(groups.keys() - selected)):
        if i % 128 == 0:
            guard()
        members = groups[g]
        require(checked.isdisjoint(members), "repeated member")
        checked.update(members)
        adverse = any(states[h] != "active" or any(True in outcomes[n][h] for n in veto)
                      for h in members)
        require((g in proposed) == (not adverse), "census disposition")
    require(checked == bindings.keys() and frozen["inputs"] == inputs
            and digest(outcomes) == inputs["decisions"], "census drift")
    guard()
    return dict(members=len(checked), families=len(groups), uniform=len(selected))
