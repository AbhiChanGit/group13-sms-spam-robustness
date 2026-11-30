"""Collect every number the poster shows into results/poster_data.json.

The poster generator (poster/build_poster.js) reads only this file, so every
number on the poster traces back to a CSV in results/.

    python code/poster_data.py
"""
import json
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from attacks import perturb  # noqa: E402
from common import RESULTS  # noqa: E402

LABELS = {
    "nb_word": "Naive Bayes (words)", "lr_word": "LogReg (words)", "svm_word": "SVM (words)",
    "svm_char": "SVM (char n-grams)", "svm_word_norm": "SVM (words) + norm",
    "svm_char_norm": "SVM (char) + norm", "charcnn": "CharCNN", "charcnn_aug": "CharCNN + aug",
    "distilbert": "DistilBERT", "distilbert_aug": "DistilBERT + aug", "distilbert_norm": "DistilBERT + norm",
    "distilbert_aug_norm": "DistilBERT + aug + norm", "fusion": "DistilBERT+CharCNN fusion",
    "fusion_aug": "Fusion + aug",
}


def main():
    clean = pd.concat([pd.read_csv(os.path.join(RESULTS, f)) for f in ("clean_baselines.csv", "clean_neural.csv")])
    clean = clean[clean.split == "test"].set_index("model")
    rob = pd.read_csv(os.path.join(RESULTS, "robustness.csv"))
    adv = pd.read_csv(os.path.join(RESULTS, "adaptive.csv")).set_index("model")
    lat = pd.read_csv(os.path.join(RESULTS, "latency.csv")).set_index("model")

    models = [m for m in LABELS if m in clean.index]
    table = []
    for m in models:
        r = rob[(rob.model == m) & (rob.strength == 1.0)].set_index("attack").recall
        table.append({
            "model": m, "label": LABELS[m],
            "acc": clean.loc[m, "accuracy"], "f1": clean.loc[m, "f1"], "fpr": clean.loc[m, "fpr"],
            "recall_clean": clean.loc[m, "recall"], "train_s": clean.loc[m, "train_seconds"],
            **{f"r_{a}": float(r[a]) for a in r.index},
            "adaptive8": float(adv.loc[m, "success_at_8"]) if m in adv.index else None,
            "adaptive_edits": float(adv.loc[m, "avg_edits_when_success"]) if m in adv.index else None,
            "cpu_ms": float(lat.loc[m, "cpu_ms_per_msg"]) if m in lat.index else None,
            "size_mb": float(lat.loc[m, "size_mb"]) if m in lat.index else None,
        })
    curves = {}
    for m in models:
        g = rob[(rob.model == m) & (rob.attack == "homoglyph")].sort_values("strength")
        curves[m] = {"label": LABELS[m], "x": g.strength.tolist(), "recall": g.recall.tolist()}
    msg = "WINNER!! You have won a FREE prize. Call now to claim your cash reward"
    examples = {a: perturb(msg, a, 0.5) for a in ("homoglyph", "leet", "separator", "typo")}
    examples["original"] = msg
    out = {"table": table, "curves": curves, "examples": examples}
    json.dump(out, open(os.path.join(RESULTS, "poster_data.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(pd.DataFrame(table).drop(columns=["model"]).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
