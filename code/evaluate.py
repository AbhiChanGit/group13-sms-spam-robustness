"""Workstream 3: robustness of every trained model under the obfuscation suite.

For each model, attack and strength, the spam in the TEST split is obfuscated
(ham untouched) and we record recall (spam caught), F1 and FPR.

    python code/evaluate.py                # all models found in weights/
    python code/evaluate.py svm_char distilbert
    python code/evaluate.py --test data/drift/mendeley.csv   # clean scores on another dataset

--test takes any CSV with columns text,y (y=1 spam). It writes
results/external_<file name>.csv with clean metrics for every model (no attacks):
this is the concept-drift test.

Outputs results/robustness.csv and results/robustness_<attack>.png.
"""
import glob
import os
import sys

import joblib
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from attacks import ATTACKS_ALL, perturb_spam  # noqa: E402
from common import RESULTS, WEIGHTS, load_split, metrics  # noqa: E402

STRENGTHS = [0.0, 0.1, 0.25, 0.5, 1.0]


class Scorer:
    """score(texts) -> higher means more spam; spam if score > threshold."""

    def __init__(self, name):
        self.name = name
        jl = os.path.join(WEIGHTS, f"{name}.joblib")
        if os.path.exists(jl):
            self.m = joblib.load(jl)
            if hasattr(self.m, "predict_proba"):
                self.score, self.threshold = (lambda t: self.m.predict_proba(t)[:, 1]), 0.5
            else:  # LinearSVC: signed distance to the separating hyperplane
                self.score, self.threshold = self.m.decision_function, 0.0
        else:
            from neural import load_model
            self.m = load_model(name)
            self.score, self.threshold = self.m.predict_proba, 0.5

    def predict(self, texts):
        return (np.asarray(self.score(list(texts))) > self.threshold).astype(int)


def all_model_names():
    names = [os.path.basename(p)[:-7] for p in glob.glob(os.path.join(WEIGHTS, "*.joblib"))]
    names += [os.path.basename(p)[:-3] for p in glob.glob(os.path.join(WEIGHTS, "*.pt"))]
    return sorted(names)


def plot(df):
    for attack in df.attack.unique():
        fig, ax = plt.subplots(figsize=(6, 4))
        sub = df[df.attack == attack]
        for name, g in sub.groupby("model"):
            ax.plot(g.strength, g.recall, marker="o", label=name)
        ax.set(title=f"Spam caught under '{attack}' obfuscation", xlabel="fraction of words obfuscated",
               ylabel="spam recall", ylim=(0, 1.02))
        ax.grid(alpha=0.3)
        ax.legend(fontsize=7, ncol=2)
        fig.tight_layout()
        fig.savefig(os.path.join(RESULTS, f"robustness_{attack}.png"), dpi=150)
        plt.close(fig)


def external(path, names):
    df = pd.read_csv(path, keep_default_na=False)
    X, y = df["text"].astype(str).tolist(), df["y"].astype(int).to_numpy()
    rows = [{"model": n, "dataset": os.path.basename(path), "n": len(y), "spam": int(y.sum()),
             **{k: round(v, 4) for k, v in metrics(y, Scorer(n).predict(X)).items()}} for n in names]
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(RESULTS, f"external_{os.path.splitext(os.path.basename(path))[0]}.csv"), index=False)
    print(out.to_string(index=False))


def main():
    args = sys.argv[1:]
    if "--test" in args:
        i = args.index("--test")
        path = args[i + 1]
        names = args[:i] + args[i + 2:] or all_model_names()
        return external(path, names)
    names = args or all_model_names()
    Xte, yte = load_split("test")
    path = os.path.join(RESULTS, "robustness.csv")
    old = pd.read_csv(path) if os.path.exists(path) else pd.DataFrame(columns=["model"])
    old = old[~old.model.isin(names)]
    rows = []
    for name in names:
        sc = Scorer(name)
        for attack in ATTACKS_ALL:
            for s in STRENGTHS:
                X = perturb_spam(Xte, yte, attack, s, seed=0)
                m = metrics(yte, sc.predict(X))
                rows.append({"model": name, "attack": attack, "strength": s,
                             **{k: round(v, 4) for k, v in m.items()}})
        clean = rows[-len(ATTACKS_ALL) * len(STRENGTHS)]
        worst = min(r["recall"] for r in rows if r["model"] == name)
        print(f"{name:22s} clean recall {clean['recall']:.3f}  worst recall {worst:.3f}")
    df = pd.concat([old, pd.DataFrame(rows)], ignore_index=True)
    df.to_csv(path, index=False)
    plot(df)
    # Compact summary: recall at full-strength attack, per model x attack.
    piv = df[df.strength == 1.0].pivot(index="model", columns="attack", values="recall")
    piv.insert(0, "clean", df[(df.strength == 0) & (df.attack == "mixed")].set_index("model").recall)
    piv.insert(1, "clean_fpr", df[(df.strength == 0) & (df.attack == "mixed")].set_index("model").fpr)
    piv.round(3).to_csv(os.path.join(RESULTS, "robustness_summary.csv"))
    print(piv.round(3).to_string())


if __name__ == "__main__":
    main()
