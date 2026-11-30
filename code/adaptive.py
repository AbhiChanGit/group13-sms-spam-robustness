"""Workstream 4: adaptive (worst-case) attack.

The rule-based suite obfuscates random words. A real spammer can do better:
try edits, see what gets through, keep the ones that work. This script
simulates that with a greedy black-box attack:

  for each test spam the model currently catches:
      repeat up to BUDGET times:
          try every (word, trick) pair: 4 tricks x every word of 3+ letters
          (a word may be edited again: stacking tricks is a legal attacker move)
          keep the single edit that lowers the model's spam score the most
          stop as soon as the message is classified as ham  -> attack succeeded

"Black-box" means the attacker only sees the model's score, not its weights.
We report attack success rate at each word budget (1..8 edited words) and the
average number of edits needed.

    python code/adaptive.py                 # all models
    python code/adaptive.py svm_char distilbert
"""
import os
import random
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from attacks import ATTACKS, WORD_RE  # noqa: E402
from common import RESULTS, load_split  # noqa: E402
from evaluate import Scorer, all_model_names  # noqa: E402

BUDGET = 8


def edit_word(text, span, attack, seed):
    s, e = span
    rng = random.Random(f"{seed}|{attack}|{text[s:e]}")
    return text[:s] + ATTACKS[attack](text[s:e], rng) + text[e:]


def attack_one(scorer, text):
    """Return (n_edits_used or None if it failed within budget, final_text, queries)."""
    queries = 0
    for step in range(1, BUDGET + 1):
        words = [m.span() for m in WORD_RE.finditer(text)]
        cands = []
        for span in words:
            for a in ATTACKS:
                cands.append(edit_word(text, span, a, step))
        if not cands:
            return None, text, queries
        scores = np.asarray(scorer.score(cands))
        queries += len(cands)
        best = int(scores.argmin())
        text = cands[best]
        if scores[best] <= scorer.threshold:
            return step, text, queries
    return None, text, queries


def main():
    names = sys.argv[1:] or all_model_names()
    Xte, yte = load_split("test")
    spam = [t for t, y in zip(Xte, yte) if y == 1]
    rows, examples = [], []
    path = os.path.join(RESULTS, "adaptive.csv")
    old = pd.read_csv(path) if os.path.exists(path) else pd.DataFrame(columns=["model"])
    old = old[~old.model.isin(names)]
    for name in names:
        sc = Scorer(name)
        caught = [t for t, p in zip(spam, sc.predict(spam)) if p == 1]
        used, qs = [], []
        for t in caught:
            n, adv, q = attack_one(sc, t)
            used.append(n)
            qs.append(q)
            if n is not None and len(examples) < 200:
                examples.append({"model": name, "edits": n, "original": t, "adversarial": adv})
        row = {"model": name, "spam_caught_clean": len(caught), "spam_total": len(spam),
               "avg_queries": round(float(np.mean(qs)), 1)}
        for b in range(1, BUDGET + 1):
            row[f"success_at_{b}"] = round(sum(u is not None and u <= b for u in used) / max(1, len(caught)), 4)
        ok = [u for u in used if u is not None]
        row["avg_edits_when_success"] = round(float(np.mean(ok)), 2) if ok else None
        rows.append(row)
        print(row)
    pd.concat([old, pd.DataFrame(rows)]).to_csv(path, index=False)
    ex_path = os.path.join(RESULTS, "adaptive_examples.csv")
    old_ex = pd.read_csv(ex_path) if os.path.exists(ex_path) else pd.DataFrame(columns=["model"])
    pd.concat([old_ex[~old_ex.model.isin(names)], pd.DataFrame(examples)]).to_csv(ex_path, index=False)


if __name__ == "__main__":
    main()
