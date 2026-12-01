# CLAUDE.md: Group 13 SMS spam robustness project

Context for AI coding assistants (Claude Code, Cursor, Copilot) and for humans. Read `README.md` for layout and commands, `ACTION_PLAN.md` for what is done and what is left.

## What this project is

Deep Learning (001), Fall 2026, University of Cincinnati, Group 13 (six members). The professor said SMS spam is too easy (simple models get about 99% accuracy). So the project measures how spam filters break under character obfuscation and an adaptive attack, and which defenses recover robustness at what cost. Final upload (code, weights, poster, IEEE report) due Dec 11, 2026.

## Rules that must not be broken

1. **One split for everyone.** Always load data through `common.load_split("train"|"val"|"test")`. Never re-split, never deduplicate differently, never tune on `test`. Model selection uses `val`.
2. **Threat model: attacks touch spam only.** Use `attacks.perturb_spam`. Ham is never perturbed; FPR is measured on clean ham.
3. **Every reported number comes from a CSV in `results/`.** Do not write numbers into the poster, report or chat from memory or estimates. If a number is needed, write or run the script that produces it.
4. **Do not change the meaning of existing results.** Changing `attacks.py`, `normalize.py`, `common.py` or the default training settings invalidates every result already in `results/`. If such a change is truly needed, say so to the group first, then rerun everything (`baselines.py`, all `neural.py` runs, `evaluate.py`, `adaptive.py`, `latency.py`, `poster_data.py`).
5. **New experiments get new run names, not overwritten ones.** Use the flags: `--seed N` adds `_sN`, `--exclude TRICK` adds `_noTRICK`. New datasets go in `data/<name>/`, outputs in `results/<descriptive_name>.csv`.
6. **Never commit `weights/`** (1.5 GB). It is gitignored.
7. **Never commit course materials or third-party PDFs** (Canvas pages, instructions, papers). They are gitignored.
8. Work on a branch, open a pull request; do not push to `main`.

## Code conventions

- Scripts run standalone from the repo root: `python code/<script>.py`. Paths come from `common.py` (based on `__file__`), never hard-coded.
- Spam is the positive class (`y = 1`). Metrics come from `common.metrics` (accuracy, precision, recall, f1, fpr).
- Models are evaluated through `evaluate.Scorer(name)`, which loads either `weights/<name>.joblib` (scikit-learn) or `weights/<name>.pt` + `.json` (PyTorch). New model types should plug into `Scorer` rather than get their own evaluation code.
- Comments explain *why*, in plain English; teammates must be able to present this code.

## Environment

Python 3.13 (3.10+ works), PyTorch with CUDA, transformers 5.x, scikit-learn 1.9. Developed on an RTX 3060 6 GB laptop GPU: DistilBERT trains in about 1 minute. On CPU only, expect 20 to 40 minutes per DistilBERT run; baselines and CharCNN are fine on CPU. The first run downloads `distilbert-base-uncased` (about 260 MB) from Hugging Face.

## Known pitfalls

- scikit-learn pipelines are pickled: any function inside a pipeline must live in an importable module (see `normalize.normalize_all`), not in `__main__`.
- Windows consoles cannot print Cyrillic look-alike characters; set `PYTHONIOENCODING=utf-8` before printing attacked text.
- The test split has only 98 spam: one message is about one point of recall. Do not claim a difference smaller than about 3 points without multiple seeds.
- Neural models catch 100% of leetspeak spam because digits are already a spam cue in this data. Treat that as a shortcut, not robustness.
- `train_seconds` for `distilbert_norm` (848 s) is an outlier caused by the machine, not the method; do not quote neural training times.
