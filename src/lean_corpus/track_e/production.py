"""Private candidate checks. Receipts convey no admission or fidelity by themselves."""

from . import boundary, cold, internal, library
from .logic import require


def candidate(tools, binary, libraries, imports, header, name, proof):
    """Confirm generated cuts against Lean's outer value, then replay under a fresh name."""
    require(
        header.startswith("theorem " + name + " ")
        and "freshWitness" not in header + proof
        and not library.UNSAFE.search(header + proof),
        "bad target",
    )
    before = imports + header + " "
    source = before + ":= " + proof
    raw = source.encode()
    output, cost = cold.run(
        tools, source, libraries, compact_stack=True, boundaries=True
    )
    spans = boundary.parse(raw, output)
    pos = len(before.encode())
    require(
        list(spans.values())
        == [[len(imports.encode()), pos, pos + 2, pos + 3, len(raw)]],
        "wrong target spans",
    )
    a = internal.inspect(tools, source, name, libraries, native_binary=binary)
    b = internal.inspect(
        tools,
        source.replace("theorem " + name + " ", "theorem freshWitness ", 1),
        "freshWitness",
        libraries,
        native_binary=binary,
    )
    require(
        internal.paired(a, b) and a["proof_refs"] == b["proof_refs"], "unstable replay"
    )
    return dict(original=a, fresh=b, offsets=spans[len(raw)], cost=cost)


def equivalent(tools, libraries, imports, reference, proof, translated, name):
    """Require *whole* theorem terms to typecheck in both directions with no applied arguments."""
    head = f"theorem {name} "
    require(
        not library.UNSAFE.search(proof)
        and all(
            h.startswith(head)
            and not library.UNSAFE.search(h)
            and not any(
                x in h for x in ("controlA", "controlB", ":=", "sorry", "admit")
            )
            for h in (reference, translated)
        ),
        "bad comparison",
    )

    def quantified(h, label):
        # This pilot uses reviewed binder telescopes and a single conclusion.
        binders, sep, result = h[len(head) :].partition(") :")
        require(sep and result.strip(), "unsupported telescope")
        return f"theorem {label} : ∀ {binders}), {result.strip()}"

    source = (
        imports
        + reference.replace(head, "theorem controlA ", 1)
        + " := "
        + proof
        + "\n"
        + quantified(translated, name)
        + " := @controlA\n"
        + quantified(reference, "controlB")
        + " := @"
        + name
    )
    output, cost = cold.run(
        tools, source, libraries, compact_stack=True, boundaries=True
    )
    spans = boundary.parse(source.encode(), output)
    require(len(spans) == 3 and len(source.encode()) in spans, "comparison incomplete")
    return dict(source=source, spans=spans, cost=cost)
