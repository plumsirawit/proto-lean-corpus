"""Bind independently authenticated per-request withdrawal checks to a joint view.

The caller opens every signed request, verifies the current registry, and
pins each assigned split independently before and after consumer reload.
The joint commitment is producer evidence only. Preserve every source check.
"""
from .formalmath_admission import digest, pin, require


def compose(parts, authority, guard, *, now):
    """Derive a view for one atomic readback. No updates to signed inputs."""
    guard()
    require(len(parts) >= 2 and parts.keys() == authority.keys() and type(now) is int
            and now >= 0, "incomplete epoch set")
    epoch = digest(["private-epoch-set-v1", authority])
    decisions = {}
    requests, epochs = set(), set()
    for name, part in parts.items():
        guard()
        binding = authority[name]
        source = part["withdrawal_epoch"]
        request = binding["request"]
        receipt = part["custody"]
        require(pin(request) and request not in requests and pin(source) and source not in epochs
                and digest(part) == binding["split"] and pin(binding["findings"])
                and receipt == binding["receipt"] and pin(receipt["manifest"])
                and source == receipt["epoch"] == binding["epoch"]
                and type(receipt["expires"]) is int and now < receipt["expires"]
                and part["decisions"] and part["material_findings"] == 0,
                "invalid component")
        requests.add(request)
        epochs.add(source)
        for key, decision in part["decisions"].items():
            checks = decision["checks"]
            prior = checks["withdrawal"]
            blind = checks["blind"]
            group = decision["closed_family"]
            state = blind["withdrawal"]
            status = {"active": "passed", "pending": "awaiting_evidence", "revoked": "failed"}
            require(pin(key) and key not in decisions and pin(group) and group == blind["family"]
                    and state in status and prior["owner"] == "Euler"
                    and prior["epoch"] == source and prior["status"] == status[state]
                    and prior["evidence"] == digest([source, key, state, group]),
                    "withdrawal evidence drift")
            combined = dict(prior, epoch=epoch, component=prior.copy(), request=request,
                            evidence=digest([epoch, request, key, group, prior]))
            decisions[key] = dict(decision, checks=dict(checks, withdrawal=combined))
    guard()
    return epoch, decisions
