# Clean Accuracy Lies: Stress-Testing SMS Spam Detectors

Group 13, Deep Learning (001), Fall 2026, University of Cincinnati.

SMS spam detection on the clean UCI benchmark is close to solved: a linear SVM on character n-grams reaches 99.2% accuracy after under a second of training. This project asks what happens when spammers obfuscate their messages. We measure how far 14 classical and neural models fall under character-level obfuscation and an adaptive black-box attack, and which defenses recover robustness at what cost in blocked ham, latency and model size.

Start here: `CLAUDE.md` (rules), `ACTION_PLAN.md` (done and left), `TEAM_MESSAGE.md` (tasks), `poster/PRESENTER_NOTES.md` (how to present).

## Layout

| Path | What |
|---|---|
| `code/common.py` | Paths, data loading, the fixed 70/15/15 split (exact duplicates removed first), metrics |
| `code/attacks.py` | Obfuscation suite: look-alike letters, leetspeak, separators, typos, mixed; applied to spam only |
| `code/normalize.py` | Defense 1: input normalization that undoes the tricks |
| `code/baselines.py` | Naive Bayes, logistic regression, linear SVMs (word and char), with and without normalization |
| `code/neural.py` | CharCNN, DistilBERT, DistilBERT + CharCNN fusion; `--aug` (defense 2, adversarial augmentation), `--norm` |
| `code/evaluate.py` | Robustness of every model, every attack, 5 strengths |
| `code/adaptive.py` | Greedy black-box adaptive attack, up to 8 word edits |
| `code/latency.py` | CPU/GPU latency per message and model size |
| `code/seed_summary.py` | Mean and spread over training seeds -> `results/seed_summary.csv`, `results/seed_findings.md` |
| `code/report_tables.py` | Report tables in `Final_Report/sections/tables/`, generated from `results/` |
| `code/poster_data.py` | Collects poster numbers into `results/poster_data.json` |
| `poster/` | Poster source (`build_poster.js`, `text.json`) and output (`Group13_Poster.pptx/.pdf`) |
| `results/` | All CSVs and plots; every number in the poster and report comes from here |
| `data/raw/` | UCI SMS Spam Collection (Almeida et al., CC BY 4.0) |
| `data/split/` | The shared train/val/test split everyone uses |
| `Final_Report/` | Study report (IEEE LaTeX) |

Model weights (`weights/`, about 1.5 GB) are not in the repository. Retrain them with the commands below (about 1 minute per transformer model on a 6 GB GPU).

## Reproduce

```
pip install torch transformers scikit-learn pandas matplotlib joblib
python code/common.py                                  # split
python code/baselines.py                               # ~5 s
python code/neural.py --model charcnn                  # also: distilbert, fusion; add --aug and/or --norm
                                                       # --seed N (extra seeds), --aug --exclude TRICK (held-out trick)
python code/evaluate.py                                # robustness.csv, robustness_summary.csv, plots
python code/evaluate.py --test data/drift/x.csv        # clean scores on another dataset (drift)
python code/adaptive.py                                # adaptive.csv, adaptive_examples.csv
python code/latency.py                                 # latency.csv
python code/seed_summary.py                            # seed spread (after --seed runs)
python code/report_tables.py                           # report tables from results/
python code/poster_data.py                             # poster numbers
cd poster && npm install pptxgenjs && node build_poster.js
```

Models trained for the poster: `nb_word lr_word svm_word svm_char svm_word_norm svm_char_norm charcnn charcnn_aug distilbert distilbert_aug distilbert_norm distilbert_aug_norm fusion fusion_aug`.

## Rules for the team

- Use the shared split in `data/split/`; never re-split.
- Every number in the poster or report must come from a CSV in `results/`.
- Work on a branch and open a pull request; do not push to `main` directly.
