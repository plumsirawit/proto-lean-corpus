"""Conservative interpretation of the isolated Lean name check."""


def classify(steps, answers):
    """One observation per distinct structural candidate in both proof DAGs.

    Require exact declaration identity, unique printed endpoints and a
    reference from the imported theorem. Never clear a hold on a miss.
    """
    if type(steps) is not int or steps < 1 or not answers:
        raise ValueError("missing sequence or observations")
    for row in answers:
        if (len(row) != 7 or any(type(x) is not int or x < 0 for x in row[:2])
                or any(type(x) is not bool for x in row[2:])):
            raise ValueError("invalid Lean response")
        if row[2] and (row[0] != 1 or not row[3]):
            raise ValueError("inconsistent parent")
        if row[5] and row[1] != 1 or row[6] and not row[5]:
            raise ValueError("inconsistent child")
    if len(answers) != 1:
        return "ambiguous_term"
    parents, children, exact, spelling, theorem, child, used = answers[0]
    if parents != 1 or children != 1:
        return "endpoint_cardinality"
    if not exact or not spelling:
        return "different_name"
    if not theorem or not child:
        return "unconfirmed_theorem"
    if not used:
        return "unconfirmed_reference"
    return "single_action" if steps == 1 else "sequence_only"
