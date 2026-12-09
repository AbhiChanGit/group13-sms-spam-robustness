"""Task 3: are our differences real or noise? Mean and spread over training seeds.

Seed 42 is the original run (no suffix, e.g. `distilbert`); extra seeds are
`distilbert_s1` ... `distilbert_s4`. This script groups runs by base model
(strips `_sN`) and reports, for each metric, the mean, sample standard
deviation, min and max over seeds.

Metrics
  clean_f1         test-split F1 from results/clean_neural.csv
  clean_recall     test-split spam recall (same file)
  clean_fpr        test-split false positive rate on ham (same file)
  recall_<attack>  spam recall with every word obfuscated (strength 1.0), results/robustness.csv
  adaptive_at_8    adaptive-attack success rate at 8 edits, results/adaptive.csv

Only training randomness varies across seeds (weight init, batch order, dropout).
The attacks themselves use fixed seeds in evaluate.py and adaptive.py, and the
augmentation schedule in neural.py is seeded by epoch, not by --seed, so it is
the same in every run.

    python code/seed_summary.py                       # default four models
    python code/seed_summary.py distilbert fusion     # any base names

Writes results/seed_summary.csv.
"""
import os
import re
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import RESULTS  # noqa: E402

DEFAULT = ["distilbert", "distilbert_aug_norm", "fusion", "charcnn"]
SEED_RE = re.compile(r"^(?P<base>.+?)(?:_s(?P<seed>\d+))?$")


def split_name(run):
    """'fusion_s3' -> ('fusion', 3); 'fusion' -> ('fusion', 42)."""
    m = SEED_RE.match(run)
    return m["base"], int(m["seed"]) if m["seed"] else 42


def per_run_table(bases):
    clean = pd.read_csv(os.path.join(RESULTS, "clean_neural.csv"))
    clean = clean[clean.split == "test"].set_index("model")
    rob = pd.read_csv(os.path.join(RESULTS, "robustness.csv"))
    rob = rob[rob.strength == 1.0].pivot(index="model", columns="attack", values="recall")
    adv = pd.read_csv(os.path.join(RESULTS, "adaptive.csv")).set_index("model")

    rows = []
    for run in clean.index:
        base, seed = split_name(run)
        if base not in bases:
            continue
        row = {"base": base, "seed": seed, "run": run,
               "clean_f1": clean.loc[run, "f1"], "clean_recall": clean.loc[run, "recall"],
               "clean_fpr": clean.loc[run, "fpr"]}
        if run in rob.index:
            row.update({f"recall_{a}": rob.loc[run, a] for a in rob.columns})
        if run in adv.index:
            row["adaptive_at_8"] = adv.loc[run, "success_at_8"]
        rows.append(row)
    return pd.DataFrame(rows).sort_values(["base", "seed"])


def main():
    bases = sys.argv[1:] or DEFAULT
    runs = per_run_table(bases)
    metrics = [c for c in runs.columns if c not in ("base", "seed", "run")]
    out = []
    for base, g in runs.groupby("base", sort=False):
        for m in metrics:
            v = g[m].dropna()
            out.append({"model": base, "metric": m, "n_seeds": len(v),
                        "seeds": " ".join(str(s) for s in g.loc[v.index, "seed"]),
                        "mean": round(v.mean(), 4), "std": round(v.std(ddof=1), 4) if len(v) > 1 else None,
                        "min": round(v.min(), 4), "max": round(v.max(), 4)})
    out = pd.DataFrame(out)
    out.to_csv(os.path.join(RESULTS, "seed_summary.csv"), index=False)
    runs.to_csv(os.path.join(RESULTS, "seed_runs.csv"), index=False)
    wide = out.pivot(index="metric", columns="model", values="mean").round(3).astype(str) + " ± " + \
        out.pivot(index="metric", columns="model", values="std").round(3).astype(str)
    print(wide.to_string())


if __name__ == "__main__":
    main()
