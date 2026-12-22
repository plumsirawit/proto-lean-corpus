"""Deterministic queue ordering for independent original-prefix module tasks."""


def order_modules(tasks, *, complexity_first=False):
    """Use a source-local prefix-size estimate, never downstream outcomes."""
    if complexity_first:
        return sorted(tasks, key=lambda task: (-task["prefix_bytes"], task["path"]))
    return sorted(tasks, key=lambda task: task["path"])
