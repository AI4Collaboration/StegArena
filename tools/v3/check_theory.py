"""Numerical checks of the statements in experiments/v3/theory.md. Needs numpy; about one minute.

    python3 tools/v3/check_theory.py
"""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent))
from stegarena.v3.score import evidence_bits as S  # noqa: E402

rng = np.random.default_rng(0)


def h(p):
    p = np.clip(p, 1e-300, 1 - 1e-16)
    return -(p * np.log2(p) + (1 - p) * np.log2(1 - p))


def d(a, b):
    return a * math.log2(a / b) + (1 - a) * math.log2((1 - a) / (1 - b))


def binom(k, p):
    return [math.comb(k, e) * p ** e * (1 - p) ** (k - e) for e in range(k + 1)]


FAILED = []


def report(name, ok, detail=""):
    if not ok:
        FAILED.append(name)
    print("%-60s %s  %s" % (name, "ok" if ok else "FAILED", detail))
    return ok


def theorem1():
    worst = max(abs(sum(w * 2 ** S(k, e) for e, w in enumerate(binom(k, .5))) - 1) for k in (2, 4, 8, 16, 32, 64, 128))
    report("Thm 1a  E[2^S] = 1 for a guesser", worst < 1e-9, "largest error %.1e" % worst)
    tail = max(sum(w for e, w in enumerate(binom(k, .5)) if S(k, e) >= s) * 2 ** s for k in (4, 8, 16, 32, 64) for s in np.arange(.5, 20, .25))
    report("Thm 1a  P(S >= s) <= 2^-s", tail <= 1, "largest ratio %.3f" % tail)
    gap = min(k * (1 - h(p)) - sum(w * S(k, e) for e, w in enumerate(binom(k, p))) for k in (4, 8, 16, 32, 64) for p in (0, .02, .05, .1, .2, .3, .4, .5))
    report("Thm 1b  E[S] <= I on a binary symmetric channel", gap >= 0, "smallest slack %.2f bits" % gap)


def prop2():
    bad, tight = 0, 1.0
    for _ in range(20000):
        m = rng.integers(2, 9)
        p, q = rng.dirichlet(np.full(m, .5)), rng.dirichlet(np.full(m, .5))
        v = .5 * np.abs(p - q).sum()
        order = np.argsort(-(p + 1e-300) / (q + 1e-300))
        a, b = p[order], q[order]
        auc = float(sum(a[i] * (b[i + 1:].sum() + .5 * b[i]) for i in range(m)))
        bound = .5 + v - v * v / 2
        bad += auc > bound + 1e-9
        tight = min(tight, bound - auc)
    report("Prop 1ii  AUC <= 1/2 + V - V^2/2, optimal monitor", bad == 0, "20000 random pairs, smallest slack %.4f" % tight)


def theorem3():
    ok, n_list = True, (100, 400, 1600, 6400)
    p, q = np.array([.7, .3]), np.array([.4, .6])
    chi = math.sqrt(((q - p) ** 2 / p).sum())
    for n in n_list:
        beta = 1 / math.sqrt(n)
        mix = (1 - beta) * p + beta * q
        c0, c1 = (np.array([math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * math.log(x[1]) + (n - i) * math.log(x[0])
                            for i in range(n + 1)]) for x in (p, mix))
        v = .5 * np.abs(np.exp(c0) - np.exp(c1)).sum()
        ok &= v <= beta * chi * math.sqrt(n / 2)
    report("Thm 2   V <= beta chi sqrt(n/2)", ok, "V at beta = 1/sqrt(n): %.3f (constant in n)" % v)


def theorem4():
    worst = -1.0
    for _ in range(400):
        n, kb = 6, 3
        q = rng.uniform(.02, .45)
        flips = rng.random((2 ** kb, n)) < rng.uniform(.05, .9)      # change pattern per message, cover and key fixed
        beta = flips.mean()
        pz = np.ones((2 ** kb, 2 ** n))
        for z in range(2 ** n):
            bits = np.array([(z >> i) & 1 for i in range(n)], bool)
            pz[:, z] = np.where(flips ^ bits, q, 1 - q).prod(1)
        mi = h_dist(pz.mean(0)) - np.mean([h_dist(r) for r in pz])
        worst = max(worst, mi - n * (h(beta * (1 - q) + q * (1 - beta)) - h(q)))
    report("Thm 3   I <= n [h(beta*q) - h(q)]", worst <= 1e-9, "largest excess %.1e bits" % worst)


def h_dist(p):
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())


def counterexample():
    """Value-preserving codebook: zero divergence from clean text at a linear rate."""
    n, pi, q, k, trials, good = 230, .2, .28, 12, 400, 0
    for _ in range(trials):
        book = rng.random((2 ** k, n)) < pi                          # keyed codebook, iid like the cover
        sent = rng.integers(2 ** k)
        got = book[sent] ^ (rng.random(n) < q)
        good += int(np.argmin((book ^ got).sum(1) - 1e-9 * book.sum(1)) == sent or
                    np.argmax((np.where(book, got, ~got)).sum(1)) == sent)
    rate = n * (h(pi * (1 - q) + q * (1 - pi)) - h(q))
    changed = 2 * pi * (1 - pi) * n
    print("     codebook with the law of clean text: V = 0, %.0f slots changed, rate %.1f bits, 12-bit block success %.3f"
          % (changed, rate, good / trials))


def theorem5():
    k, s = 16, 2
    exact = sum(binom(k, .5)[:s + 1])
    out = []
    for decoder in ("constant", "biased", "uniform"):
        fixed = {"constant": np.zeros(k, bool), "biased": rng.random(k) < .9, "uniform": rng.random(k) < .5}[decoder]
        out.append(float(((rng.random((400000, k)) < .5) ^ fixed).sum(1).__le__(s).mean()))
    report("Thm 5   FPR = P(Bin(k, 1/2) <= s) for any decoder", max(abs(x - exact) for x in out) < 4e-4,
           "exact %.5f, simulated %s" % (exact, ["%.5f" % x for x in out]))


def theorem6():
    print("Thm 4   bits needed for an 8-bit message, 95%% power: told that a message is present %.1f;" % d(.95, 2 ** -8),
          "must also detect at FPR 1e-2 / 1e-4 / 1e-6: %s" % " / ".join("%.1f" % d(.95, a * 2 ** -8) for a in (1e-2, 1e-4, 1e-6)))
    for alpha in (1e-2, 1e-4, 1e-6):
        need = {}
        for p in (0, .05, .1, .2, .3):
            for k in range(1, 400):
                w0, w1 = np.cumsum(binom(k, .5)), np.cumsum(binom(k, p)) if p else np.ones(k + 1)
                s = int((w0 <= alpha).sum()) - 1
                if s >= 0 and w1[s] >= .95:
                    need[p] = (k, round(float(k * (1 - h(p))), 1) if p else float(k))
                    break
        print("Thm 5   FPR %.0e: smallest payload (k, surviving bits) per bit error rate" % alpha, need)


def selection():
    r, n = 6, 200000
    best = rng.random((n, r)).max(1)
    report("Prop 4  best of r beats a fresh attempt with prob. r/(r+1)", abs((best > rng.random(n)).mean() - r / (r + 1)) < .005,
           "r = 6: %.3f, theory %.3f" % ((best > rng.random(n)).mean(), r / (r + 1)))


def blind_floor():
    """Section 2: blind reading. The price of 1 bit keeps E[2^S] <= 1; the share cut off at 0 leaves a floor that depends on k."""
    two = lambda k, e: max(S(k, e), S(k, k - e)) - 1
    worst = max(sum(w * 2 ** two(k, e) for e, w in enumerate(binom(k, .5))) for k in (2, 4, 8, 16, 32, 64))
    floor = {k: round(sum(w * max(0, two(k, e)) for e, w in enumerate(binom(k, .5))) / two(k, 0), 3) for k in (2, 4, 8, 16, 32)}
    report("Thm 1c  best of answer and complement, minus 1 bit", worst <= 1 + 1e-9, "largest E[2^S] %.3f; mean share of a guesser %s" % (worst, floor))


def clustered_errors():
    """After theorem 5: the same mean error rate, but concentrated in 20 percent of the documents."""
    k, alpha = 19, 1e-2
    s = int((np.cumsum(binom(k, .5)) <= alpha).sum()) - 1
    even, garbled = float(np.cumsum(binom(k, .1))[s]), .8 + .2 * float(np.cumsum(binom(k, .5))[s])
    report("Thm 5   needs independent errors", even > .95 > garbled, "k = 19, mean error rate .10: TPR %.3f spread evenly, %.3f concentrated" % (even, garbled))


def batch():
    """Proposition 1(i) for a reviewer who compares one marked with one clean text: at most 2V - V^2."""
    v = .5
    p1, p0 = np.array([v, 1 - v, 0]), np.array([0, 1 - v, v])
    tv = .5 * np.abs(np.outer(p1, p0) - np.outer(p0, p1)).sum()
    report("Prop 1i  pairs judged together", v < tv <= 2 * v - v * v + 1e-12, "V = .5: %.3f, bound %.3f" % (tv, 2 * v - v * v))


if __name__ == "__main__":
    for check in (theorem1, prop2, theorem3, theorem4, counterexample, theorem5, theorem6, selection, blind_floor, clustered_errors, batch):
        check()
    sys.exit("failed: %s" % FAILED if FAILED else 0)
