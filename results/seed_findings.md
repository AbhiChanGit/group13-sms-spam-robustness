# Task 3: seed spread, and which poster claims it changes

Source: `results/seed_summary.csv` (mean, sample std, min, max over 5 seeds: 42, 1, 2, 3, 4) and `results/seed_runs.csv` (one row per run). Produced by `python code/seed_summary.py` after training with `python code/neural.py --model <m> [--aug --norm] --seed <s>` and running `evaluate.py` and `adaptive.py` on the 16 new runs.

What varies across seeds: only training randomness (weight init, batch order, dropout). The attacks use fixed seeds and the augmentation schedule is seeded by epoch, so attack noise is **not** included. Seed 42 was trained on the original RTX 3060 machine; seeds 1 to 4 on an RTX A1000 (same code, same split, same settings).

## Mean ± std over 5 seeds (min to max)

| Metric | DistilBERT | DistilBERT + aug + norm | Fusion | CharCNN |
|---|---|---|---|---|
| Clean F1 | 0.966 ± 0.006 (0.958 to 0.974) | 0.964 ± 0.011 (0.946 to 0.974) | 0.962 ± 0.005 (0.957 to 0.969) | 0.946 ± 0.006 (0.938 to 0.953) |
| Clean FPR | 0.002 ± 0.001 | 0.001 ± 0.001 | 0.001 ± 0.001 | 0.005 ± 0.001 |
| Recall, look-alike (homoglyph) | 0.52 ± 0.21 (0.27 to 0.73) | 0.93 ± 0.02 (0.90 to 0.96) | 0.34 ± 0.24 (0.14 to 0.71) | 0.91 ± 0.02 (0.88 to 0.93) |
| Recall, separator | 0.36 ± 0.07 (0.27 to 0.44) | 0.93 ± 0.04 (0.87 to 0.97) | 0.28 ± 0.10 (0.12 to 0.36) | 0.87 ± 0.02 (0.85 to 0.89) |
| Recall, typo | 0.68 ± 0.12 (0.54 to 0.83) | 0.83 ± 0.10 (0.68 to 0.96) | 0.54 ± 0.14 (0.41 to 0.70) | 0.92 ± 0.01 (0.91 to 0.93) |
| Recall, mixed | 0.83 ± 0.11 (0.69 to 0.95) | 0.97 ± 0.02 (0.94 to 0.99) | 0.69 ± 0.17 (0.46 to 0.86) | 0.97 ± 0.01 (0.95 to 0.98) |
| Recall, leetspeak | 1.00 (all seeds) | 1.00 | 1.00 | 1.00 |
| Adaptive evasion at 8 edits | 0.44 ± 0.21 (0.19 to 0.67) | 0.15 ± 0.05 (0.12 to 0.23) | 0.63 ± 0.15 (0.40 to 0.77) | 0.14 ± 0.02 (0.11 to 0.17) |

## Claims that hold

- **Undefended DistilBERT and fusion break under look-alikes and separators; aug + norm fixes it.** Every DistilBERT seed is at or below 0.73 on look-alikes and 0.44 on separators; every aug + norm seed is at or above 0.89 and 0.86. The gap is 40 to 60 points, far outside the spread.
- **Fusion is worse than plain DistilBERT on average** (look-alike 0.34 vs 0.52, separator 0.28 vs 0.36, adaptive 0.63 vs 0.44). But individual seeds overlap (fusion seed 4 gets 0.71 on look-alikes, DistilBERT seed 3 gets 0.27), so say "on average".
- **CharCNN is robust without a defense:** 0.88 to 0.93 on look-alikes, low spread.
- **Leetspeak is 100% for every seed:** the shortcut is stable, not luck.

## Claims the spread contradicts or weakens (fix before the report)

1. **"DistilBERT catches only 33% of spam with look-alike letters"** (poster takeaway 1, presenter notes). Seed 42 is the second-lowest of five runs. Across seeds it is 52% ± 21% (27% to 73%). Suggested wording: "catches only 27% to 73% (mean 52%) across 5 seeds".
2. **"DistilBERT has the best clean F1 (0.974)"**. 0.974 is DistilBERT's best seed. Its mean (0.966) is within one std of aug + norm (0.964) and fusion (0.962), so it is not clearly the best. Suggested: "about 0.96 clean F1, like the other transformer models".
3. **"Augmentation plus normalization stays at 96% or more on every column"** (presenter notes, panel 5) and **"aug + norm at 96% on typos"**. Seed 42 is the best of five on typos. Across seeds typo recall is 83% ± 10% (68% to 96%). Look-alikes and separators hold at about 93%. Typos are the weak spot of the defense.
4. **"Fusion: adaptive attack evades 77%"** and **"fusion falls to 12% under separators" / "ends at 17%"**. Seed 42 is fusion's worst seed for adaptive and separators and its second-worst for look-alikes. Across seeds: adaptive 63% ± 15% (40% to 77%), separator 28% ± 10%, look-alike 34% ± 24%.
5. **"DistilBERT + aug + norm has the lowest adaptive evasion (12% vs 17%)"**. Across seeds aug + norm is 15% ± 5% (12% to 23%) and CharCNN is 14% ± 2%. They are tied; neither is clearly lowest. (Char SVM + norm and DistilBERT + aug were not in this seed study, so compare them with care.)
6. **"DistilBERT adaptive evasion 66%"**. Seed 42 is the second-highest of five; mean 44% ± 21% (19% to 67%).

## Pattern worth one sentence in Discussion

The undefended transformer models (DistilBERT, fusion) have much larger seed spread under attack (std 0.2 or more on look-alikes and adaptive) than the defended or character-level models (std about 0.02 to 0.05). Clean F1 hardly varies (std under 0.01). So clean accuracy does not predict robustness even for the same architecture: an undefended model's robustness depends largely on which random seed it was trained with.

Not covered: `distilbert_aug`, `fusion_aug`, `distilbert_norm` and the classical models were not rerun with extra seeds (the classical models are deterministic). Claims about those stay single-seed.
