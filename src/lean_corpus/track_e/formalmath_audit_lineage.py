"""Independent checks of registry ancestry and directed family quarantine.

Run on complete, independently pinned producer inputs. Nothing here issues
a status, amends a decision, admits a pair or grants access.
"""
from collections import defaultdict, deque

from .formalmath_admission import digest, pin, require
from .formalmath_goal_projection import project

LEVELS = ("active", "pending", "revoked")


def ancestry(registry, *, withdrawn, held, guard):
    """Topological propagation. Unknown parents never grant active status."""
    guard()
    nodes = registry["nodes"]
    require(nodes and all(map(pin, nodes)), "ancestry inventory")
    blocked = set(withdrawn)
    pending = set(held)
    for label, target in (("withdrawn", blocked), ("objections", blocked), ("holds", pending)):
        values = registry[label]
        require(type(values) is list and values == sorted(set(values))
                and all(map(pin, values)), "ancestry registry")
        target.update(values)
    wait, children, scores = {}, defaultdict(list), {}
    for i, (name, node) in enumerate(nodes.items()):
        if i % 512 == 0:
            guard()
        ids, parents = node["identities"], node["parents"]
        require(type(parents) is list and type(ids) is list and ids
                and all(map(pin, ids + parents)) and pin(node["evidence"])
                and node["state"] in LEVELS, "ancestry node")
        scope = set(ids) | {name}
        score = LEVELS.index(node["state"])
        if scope & blocked:
            score = 2
        if scope & pending or node.get("reviewed") is not True:
            score = max(score, 1)
        wait[name] = 0
        for parent in set(parents):
            if parent in nodes:
                children[parent].append(name)
                wait[name] += 1
            else:
                score = max(score, 2 if parent in blocked else 1)
        scores[name] = score
    ready = deque(k for k, v in wait.items() if v == 0)
    visited = 0
    while ready:
        if visited % 512 == 0:
            guard()
        current = ready.popleft()
        visited += 1
        for child in children[current]:
            wait[child] -= 1
            scores[child] = max(scores[child], scores[current])
            if wait[child] == 0:
                ready.append(child)
    require(visited == len(nodes), "ancestry cycle")
    result = {}
    for action, root in registry["actions"].items():
        require(pin(action) and root in nodes and action in nodes[root]["identities"]
                and nodes[root]["parents"], "action binding")
        result[action] = LEVELS[scores[root]]
    guard()
    return result


def audit_families(units, features, edges, rows, references, seeds, *, guard):
    """Flood equalities, then independently iterate directed holds to stability."""
    guard()
    require(units and units.keys() == features.keys() == references.keys()
            and set(seeds) <= units.keys(), "family inventory")
    links, buckets, actions = defaultdict(set), defaultdict(list), set()
    for i, (h, unit) in enumerate(units.items()):
        if i % 256 == 0:
            guard()
        require(pin(h) and unit["ids"] and type(references[h]) is list
                and len(set(references[h])) == len(references[h])
                and all(map(pin, references[h])), "member binding")
        for k in ("normalized", "qualified", "structural", "screen_family", "local_family"):
            value = (unit if k.endswith("_family") else features[h])[k]
            require(pin(value), "family key")
            buckets[k, value].append(h)
        for key in unit["ids"]:
            require(pin(key) and key in rows and key not in actions
                    and rows[key]["pair_id"] == key, "action coverage")
            actions.add(key)
            row = rows[key]
            for k in ("declaration", "family", "visible_group"):
                require(pin(row[k]), "action identity")
                buckets[k, row[k]].append(h)
            buckets["context", digest(project(row["goals"]).suffix)].append(h)
    require(actions == rows.keys(), "extra action")
    for handles in buckets.values():
        for a, b in zip(handles, handles[1:]):
            links[a].add(b)
            links[b].add(a)
    for a, b in edges:
        require(a in units and b in units, "unknown provenance")
        links[a].add(b)
        links[b].add(a)
    unseen, groups = set(units), {}
    visited = 0
    while unseen:
        todo = [unseen.pop()]
        members = []
        while todo:
            if visited % 256 == 0:
                guard()
            visited += 1
            h = todo.pop()
            members.append(h)
            fresh = unseen & links[h]
            todo.extend(fresh)
            unseen.difference_update(fresh)
        g = digest(sorted(members))
        groups.update(dict.fromkeys(members, g))
    names = {features[h]["qualified"]: groups[h] for h in units}
    parents = defaultdict(set)
    for h, refs in references.items():
        parents[groups[h]].update(names[v] for v in refs if v in names)
    held = {groups[h] for h in seeds}
    while True:
        guard()
        extra = {g for g, refs in parents.items() if g not in held and refs & held}
        if not extra:
            break
        held.update(extra)
    guard()
    return {h for h in units if groups[h] in held}, groups
