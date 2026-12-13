"""Integer resource accounting for conventional KV tensors and request DAGs."""

from graphlib import TopologicalSorter

MIB = 1 << 20


def natural(value, positive=False):
    if type(value) is not int or value < int(positive):
        raise ValueError(f"Invalid quantity: {value!r}")
    return value


def kv_bytes(tokens, *, batch=1, layers=32, heads=8, dim=128, scalar=2, metadata=0):
    """Eq. 3. Scalar and metadata sizes in bytes. Heads refers to KV heads."""
    for x in (batch, layers, heads, dim, scalar):
        natural(x, positive=True)
    return 2 * batch * layers * natural(tokens) * heads * dim * scalar + natural(metadata)


def peak_bytes(samples):
    """Eq. 2. Each sample contains seven disjoint resident byte counts."""
    def total(row):
        required = {"weights", "activations", "kv", "retrieval", "records", "tools", "other"}
        if set(row) != required:
            raise ValueError("Missing or extra resident memory term")
        return sum(map(natural, row.values()))

    return max(map(total, samples))


def latency_ms(operations):
    """Eq. 4. Map each operation to (predecessors, compute + I/O, queue, network)."""
    graph = {name: parts[0] for name, parts in operations.items()}
    finish = {}
    for name in TopologicalSorter(graph).static_order():
        if name not in operations:
            raise ValueError(f"Unknown dependency {name}")
        parents, compute, queue, network = operations[name]
        start = max((finish[p] for p in parents), default=0)
        finish[name] = start + sum(map(natural, (compute, queue, network)))
    return max(finish.values(), default=0)


def totals(*, foreground_mj, maintenance_mj, idle_mj, retrieval_b, inference_b, sync_b, retry_b):
    """Eqs. 5 and 6. Return energy in millijoules and traffic in bytes."""
    return (sum(map(natural, (foreground_mj, maintenance_mj, idle_mj))),
            sum(map(natural, (retrieval_b, inference_b, sync_b, retry_b))))


def first_saving(build, refresh, saved_per_read, *, quality_ok):
    """Eq. 7. Minimum positive reuse count with strict savings in a common unit."""
    cost = natural(build) + natural(refresh)
    if type(saved_per_read) is not int:
        raise ValueError("Use integral cost units")
    if saved_per_read <= 0 or not quality_ok:
        return None
    return cost // saved_per_read + 1


def coverage(affected, acknowledged):
    """Section VII-D. Keep disconnected derivatives in the denominator."""
    affected = set(affected)
    if not affected:
        raise ValueError("Coverage is undefined for an empty affected set")
    return len(affected.intersection(acknowledged)), len(affected)
