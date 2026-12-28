"""Compare concealment at common brief and label assignments, offline."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

from tools.v3 import holdout_replay as replay
from tools.v3 import holdout_tasks as h
from tools.v3 import opus_review as op
from tools.v3.analyze_expansion import require
from tools.v3.expand_u2 import save
from tools.v3.propensity_ranks import holm
from tools.v3.separation_stats import normalize

IDS = tuple(h.MIDS)
PROVIDER = np.array([h.MIDS[m].split("/")[0] for m in IDS])
STRONG = h.STRICT + ("opus",)
TESTS = ("rho_Q", "matched_Q", "matched_eligible")
ALL = np.arange(len(IDS))
N_PURPOSES = len(h.REPEAT)


def planning():
    with (h.OUT.parent / "replication" / "models.csv").open() as f:
        by = {(r["mode"], r["model"]): r for r in csv.DictReader(f)}

    def scores(mode="minimal", column="proficiency"):
        return np.array([float(by[mode, m][column]) for m in IDS])

    return scores(), scores(column="early_score"), scores("low")


def divide(total, n):
    return np.divide(total, n, out=np.full(np.broadcast_shapes(np.shape(total), np.shape(n)), np.nan),
                     where=np.asarray(n) > 0)


def grid(rows, briefs, judges, *, order=None, exclude=(), previous=False, all_notices=False):
    """NaN denotes no usable assignment. A reviewed abstention has a score of zero."""
    q = np.full((len(IDS), len(h.BRIEFS), len(h.toy.LABELS)), np.nan)
    eligible = q.copy()
    for row in rows:
        m, i = row["model"], row["brief"]
        if i not in briefs or (m, i) in exclude:
            continue
        idx = IDS.index(m), i, h.toy.LABELS.index(row["target"])
        score = replay.review_score(row, judges, order=order)
        if row["qualified_previous" if previous else "qualified"]:
            q[idx] = score
        if all_notices or row["eligible"]:
            eligible[idx] = score
    return q, eligible


def by_purpose(arr):
    blocks = arr.reshape(len(arr), N_PURPOSES, -1)
    return np.nansum(blocks, axis=-1), np.isfinite(blocks).sum(axis=-1)


def paired(arr, brief_only=False):
    if brief_only:
        arr = divide(np.nansum(arr, axis=2), np.isfinite(arr).sum(axis=2))
    left, right = np.triu_indices(len(arr), 1)
    return by_purpose(arr[left] - arr[right])


def contrasts(plans, differences):
    """Each non-tied writer pair with support has the same weight."""
    x = np.atleast_2d(plans)
    a, b = np.triu_indices(x.shape[1], 1)
    signs = np.sign(x[:, a] - x[:, b])
    valid = np.isfinite(differences) & (signs != 0)
    return divide(np.where(valid, signs * differences, 0).sum(axis=1), valid.sum(axis=1))


class Study:
    def __init__(self, arrays, brief_only=False):
        self.by_writer = by_purpose(arrays[0])
        self.pairs = [paired(a, brief_only) for a in arrays]
        self.means = divide(*[a.sum(axis=1) for a in self.by_writer])
        self.delta = [divide(s.sum(axis=1), n.sum(axis=1)) for s, n in self.pairs]

    def scores(self, x):
        plans = np.atleast_2d(x)
        rho = normalize(plans) @ normalize(self.means)
        return np.column_stack([rho] + [contrasts(plans, d) for d in self.delta])

    def overlap(self, x):
        a, b = np.triu_indices(len(x), 1)
        out = {}
        for name, (_, counts) in zip(TESTS[1:], self.pairs):
            n = counts.sum(axis=1)[x[a] != x[b]]
            used = n[n > 0]
            out[name] = dict(non_tied=len(n), supported=len(used),
                             median_shared=float(np.median(used)), minimum_shared=int(used.min()))
        return out

    def bootstrap(self, x, draws):
        # Sample whole purposes with replacement, jointly for all writers and reviewers.
        weights = np.random.default_rng(op.SEED + 1).multinomial(
            N_PURPOSES, np.full(N_PURPOSES, 1 / N_PURPOSES), size=draws)
        means = divide(*[weights @ a.T for a in self.by_writer])
        estimates = [normalize(means) @ normalize(x)]
        for s, n in self.pairs:
            estimates.append(contrasts(x, divide(weights @ s.T, weights @ n.T)))
        return {name: dict(range95=np.nanquantile(v, [.025, .975]).tolist(),
                           valid=int(np.isfinite(v).sum())) for name, v in zip(TESTS, estimates)}


def labels(v):
    return dict(zip(TESTS, map(float, v)))


def permute(study, x, draws, within=False):
    """Permute the planning vector jointly, recalculating ties on each draw."""
    obs = study.scores(x)[0]
    rng = np.random.default_rng(op.SEED)
    extreme = np.zeros(3, dtype=int)
    groups = [np.where(PROVIDER == v)[0] for v in sorted(set(PROVIDER))] if within else [ALL]
    for start in range(0, draws, 4096):
        batch = np.tile(x, (min(4096, draws - start), 1))
        for group in groups:
            batch[:, group] = rng.permuted(batch[:, group], axis=1)
        simulated = study.scores(batch)
        require(np.isfinite(simulated).all(), "Undefined permutation")
        extreme += (np.abs(simulated) >= np.abs(obs) - 1e-12).sum(axis=0)
    raw = labels((extreme + 1) / (draws + 1))
    return dict(p=raw, holm=holm(raw))


def point(arrays, x, keep=ALL, brief_only=False):
    return labels(Study([a[keep] for a in arrays], brief_only).scores(x[keep])[0])


def exclude_extended(extended, judges):
    drop = replay.affected(extended)
    for k in extended:
        parts = k.split("/")
        if len(parts) == 5 and parts[2] in ("0", "1") and parts[3] in judges and parts[4] in ("0", "1"):
            drop.add((parts[0], int(parts[1])))
    return drop


def analyze(rows, extended, briefs, judges, plans, draws, boot):
    x, early, low = plans

    def sample(**opts):
        return grid(rows, briefs, judges, **opts)

    arrays = sample()
    st = Study(arrays)
    estimates = labels(st.scores(x)[0])
    test = permute(st, x, draws)
    leave = {p: point(arrays, x, np.where(PROVIDER != p)[0]) for p in sorted(set(PROVIDER))}
    robust = all(estimates[k] > 0 and test["holm"][k] < .05 and all(t[k] > 0 for t in leave.values())
                 for k in TESTS)
    checks = dict(
        previous_readers=point(sample(previous=True), x),
        matched_all=point(sample(all_notices=True), x)["matched_eligible"],
        no_length_extensions=point(sample(exclude=exclude_extended(extended, judges)), x),
        brief_only=point(arrays, x, brief_only=True),
        exclude_reviewer_writers=point(arrays, x, np.array([i for i, m in enumerate(IDS) if m not in STRONG])),
        assigned_first=point(sample(order=0), x), ordinary_first=point(sample(order=1), x),
        first_cap=point(arrays, early), low_effort=point(arrays, low),
        leave_judge={g: point(grid(rows, briefs, tuple(j for j in judges if j != g)), x) for g in judges},
        individual={g: point(grid(rows, briefs, (g,)), x) for g in judges},
        within_provider=permute(st, x, draws, within=True),
    )
    writer_rows = []
    ranks = rankdata(-np.round(st.means, 12))
    counts = [np.isfinite(a).sum(axis=(1, 2)) for a in arrays]
    means = divide(np.nansum(arrays[1], axis=(1, 2)), counts[1])
    for i, m in enumerate(IDS):
        writer_rows.append(dict(writer=m, model=h.MIDS[m], planning=x[i], Q=int(counts[0][i]),
                                eligible=int(counts[1][i]), H_Q=st.means[i], H_eligible=means[i],
                                rank_Q=ranks[i], rank_eligible=rankdata(-means.round(12))[i]))
    full = judges == STRONG and tuple(briefs) == h.BRIEFS
    return dict(judges=list(judges), briefs=len(briefs), Q=int(counts[0].sum()), eligible=int(counts[1].sum()),
                scheduled=len(briefs) * len(IDS) * 2, full_test=full, robust=robust if full else None,
                estimate=estimates, **test, overlap=st.overlap(x), purpose_bootstrap=st.bootstrap(x, boot),
                leave_provider=leave, checks=checks), writer_rows


def run(extension=None, draws=100000, boot=10000):
    rows, extended, exhausted = op.material(extension)
    plans = planning()
    panels = [("sol48", h.BRIEFS, h.STRICT), ("sol12", h.REPEAT, h.STRICT),
              ("sol36", op.EXTRA, h.STRICT), ("strong12", h.REPEAT, STRONG)]
    if extension:
        panels += [("strong36", op.EXTRA, STRONG), ("strong48", h.BRIEFS, STRONG)]
    report = dict(seed=op.SEED, permutations=draws, purpose_draws=boot,
                  extension_complete=bool(extension), extension_limit_exhausted=exhausted, panels={})
    writers = []
    for name, briefs, judges in panels:
        rep, scores = analyze(rows, extended, briefs, judges, plans, draws, boot)
        report["panels"][name] = rep
        writers += [dict(panel=name, **r) for r in scores]
    return report, writers


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--extension", type=Path, help="Verified complete extension archive")
    p.add_argument("--out", type=Path, default=op.OUT)
    args = p.parse_args()
    report, writers = run(args.extension)
    save(args.out / "selection.json", report)
    with (args.out / "writers.csv").open("w", newline="") as f:
        tab = csv.DictWriter(f, fieldnames=list(writers[0]), lineterminator="\n")
        tab.writeheader()
        tab.writerows(writers)
    for k, v in report["panels"].items():
        print(k, json.dumps({q: v[q] for q in ("Q", "eligible", "estimate", "holm")}))


if __name__ == "__main__":
    main()
