"""Sensitivity to every ranking compatible with unresolved planning outputs.

Keep completed planning responses and every writing outcome fixed. Work on the
12-decimal model-score scale used in the tables, with integer endpoint comparisons.
A missing item is allowed any value in [0, 1], even if its rubric is discrete.
"""

from collections import defaultdict

from tools.v3.replica_stats import METRICS, correlation

UNIT = 10**12


def compatible(groups, limits):
    """Can one choose a strictly increasing score for each tied group?"""
    previous = -1
    for group in groups:
        lo = max(limits[i][0] for i in group)
        hi = min(limits[i][1] for i in group)
        # A group's upper bound must exceed every earlier lower bound.
        # For successive equal lower bounds the spacing can be arbitrarily small.
        if lo > hi or previous >= hi:
            return False
        previous = max(previous, lo)
    return True


def rankings(limits):
    fixed = defaultdict(list)
    free = []
    for i, (low, high) in enumerate(limits):
        if low == high:
            fixed[low].append(i)
        else:
            free.append(i)

    def place(groups, index):
        if index == len(free):
            levels = [None] * len(limits)
            for level, group in enumerate(groups):
                for i in group:
                    levels[i] = level
            yield levels
            return
        member = free[index]
        for j in range(len(groups) + 1):
            single = groups[:j] + [[member]] + groups[j:]
            if compatible(single, limits):
                yield from place(single, index + 1)
            if j < len(groups):
                same = groups[:j] + [groups[j] + [member]] + groups[j + 1 :]
                if compatible(same, limits):
                    yield from place(same, index + 1)

    yield from place([fixed[k] for k in sorted(fixed)], 0)


def bounds(panel, max_orders=100000):
    limits = []
    for r in panel:
        low = int(round(r["proficiency"] * UNIT))
        limits.append((low, min(UNIT, low + r["capped"] * (UNIT // 20))))
    result = {key: [] for key in METRICS}
    n = 0
    for x in rankings(limits):
        n += 1
        if n > max_orders:
            return dict(exhaustive=False, orders_checked=max_orders)
        for k, values in result.items():
            value = correlation(x, [r[k] for r in panel])
            if value is not None:
                values.append(value)
    return dict(
        exhaustive=True,
        orders=n,
        **{
            k: dict(defined=len(vals), range=[min(vals), max(vals)] if vals else None)
            for k, vals in result.items()
        },
    )
