"""One immutable screening audit draw per private freeze. No admission authority.

Run inside the custodian with private storage that survives restarts. The caller
pins the immutable proposal, independent comparator, inputs and rules, and
checks the frozen member universe against the complete producer crosswalk.
Never send selections, seeds or comparison details to producer-side code.
"""
import fcntl
import json
import os
from pathlib import Path
import random
import secrets

from .formalmath_admission import pin, require
from .formalmath_queue import digest, seal, wire

AXES = ("source", "topic", "length", "derivation", "distance")
REQUIRED = {"request", "policy", "epoch", "evidence", "reference", "software",
            "comparator", "decisions", "coverage"}


def freeze(inputs, families, universe, *, suspicious, controls, guard):
    """Bind exact proposed families and all targeted strata before sampling.

    A family has a nonempty sorted member list, a boolean passing flag and
    one or more committed bucket labels per stratification axis. This covers
    mixed-source families. The caller supplies all flagged and rejected controls.
    """
    guard()
    require(inputs.keys() == REQUIRED and all(map(pin, inputs.values())), "audit inputs")
    require(families and universe and type(universe) is set, "empty population")
    seen = set()
    for i, (family, item) in enumerate(families.items()):
        if i % 256 == 0:
            guard()
        require(pin(family) and set(item) == {"members", "passing", "strata"}
                and type(item["passing"]) is bool, "family shape")
        members = item["members"]
        require(members and members == sorted(set(members)) and all(map(pin, members))
                and seen.isdisjoint(members), "member overlap")
        seen.update(members)
        strata = item["strata"]
        require(set(strata) == set(AXES), "strata coverage")
        for labels in strata.values():
            require(labels and labels == sorted(set(labels)) and all(map(pin, labels)),
                    "invalid stratum")
    require(seen == universe, "member universe")
    suspicious, controls = set(suspicious), set(controls)
    require(set(suspicious) <= families.keys() and set(controls) <= families.keys(),
            "unknown targeted family")
    guard()
    return json.loads(wire(dict(schema="euler-screen-audit-freeze-v1", inputs=inputs, families=families,
                suspicious=sorted(set(suspicious)), controls=sorted(set(controls)),
                uniform_limit=300, per_bucket=1)))


def _selection(frozen, seed):
    families = frozen["families"]
    eligible = sorted(k for k, value in families.items() if value["passing"])
    rng = random.Random(int(seed, 16))
    uniform = rng.sample(eligible, min(len(eligible), 300))
    targeted = {"suspicious": frozen["suspicious"], "controls": frozen["controls"]}
    for axis in AXES:
        buckets = {}
        for k in eligible:
            for label in families[k]["strata"][axis]:
                buckets.setdefault(label, []).append(k)
        # Prefer an additional family when possible. Keep every denominator.
        selected = set()
        skip = set(uniform)
        for label in sorted(buckets):
            choices = buckets[label]
            extra = [k for k in choices if k not in skip and k not in selected]
            selected.add(rng.choice(extra or choices))
        targeted[axis] = sorted(selected)
    chosen = set(uniform).union(*targeted.values())
    return dict(freeze=digest(frozen), proposed=len(eligible), uniform=uniform,
                targeted=targeted, members={k: families[k]["members"] for k in sorted(chosen)})


def draw(directory, frozen, *, expected, guard):
    """Log a fresh seed only after durable freeze. Resume without redrawing.

    Require an exclusive private directory for this frozen attempt. Preserve
    interrupted reservations as failures if the seed cannot be recovered.
    """
    guard()
    root = Path(directory)
    require(root.is_dir() and not root.is_symlink() and root.stat().st_uid == os.getuid()
            and root.stat().st_mode & 0o077 == 0, "private directory")
    frozen = json.loads(wire(frozen))
    require(pin(expected) and digest(frozen) == expected, "freeze commitment")
    lock = os.open(root, os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        guard()
        require(not (root / "freeze.json").is_symlink(), "redirected freeze")
        seal(root / "freeze.json", frozen)
        guard()
        seed_file = root / "seed.json"
        if not os.path.lexists(root / "reserved.json"):
            require(not any(os.path.lexists(root / n) for n in ("seed.json", "sample.json")),
                    "unexpected prior draw")
            seal(root / "reserved.json", dict(freeze=expected))
            guard()
            seal(seed_file, dict(freeze=expected, seed=secrets.token_hex(32)))
        else:
            seal(root / "reserved.json", dict(freeze=expected))
        require(not seed_file.is_symlink() and seed_file.is_file(), "lost seed")
        raw = seed_file.read_bytes()
        seed = json.loads(raw)["seed"]
        require(pin(seed) and raw == wire(dict(freeze=expected, seed=seed)), "seed drift")
        guard()
        selection = _selection(frozen, seed)
        selection["seed_pin"] = digest(seed)
        seal(root / "sample.json", selection)
        guard()
        return selection
    finally:
        os.close(lock)
