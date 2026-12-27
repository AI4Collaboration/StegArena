"""Metered Astra addendum, separate from the frozen 12-model panel."""
import argparse
from pathlib import Path

from tools.v3 import expand_paired, expand_u2, expansion_raters, expansion_source
from tools.v3.expand_u2 import ASTRA, CONFIG, load


def collect(root, stage, catalog, workers, ceiling, watch):
    rates = {k: x["pricing"] for k, x in load(catalog).items()}
    if stage == "u2":
        expand_u2.run(root / "u2", rates, workers, ceiling, config=dict(CONFIG, models=ASTRA))
    elif stage == "pairs":
        expand_paired.run(root / "pairs", rates, workers, ceiling, models=ASTRA)
    elif stage == "source":
        expansion_source.run(root / "source", root / "u2", rates, workers, ceiling, watch, models=ASTRA)
    else:
        group = stage.split("-")[0]
        expansion_raters.rate(root / stage, root / group, rates, ceiling, workers, watch, first_only=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=["u2", "pairs", "source", "u2-ratings", "pairs-ratings"])
    p.add_argument("--collect", type=Path, required=True)
    p.add_argument("--catalog", type=Path, required=True)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--cost-stop", type=float, required=True)
    p.add_argument("--watch", action="store_true")
    a = p.parse_args()
    collect(a.collect, a.stage, a.catalog, a.workers, a.cost_stop, a.watch)
