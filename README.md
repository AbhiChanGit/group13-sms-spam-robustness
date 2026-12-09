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
python code/poster_data.py                             # poster numbers
cd poster && npm install pptxgenjs && node build_poster.js
```

Models trained for the poster: `nb_word lr_word svm_word svm_char svm_word_norm svm_char_norm charcnn charcnn_aug distilbert distilbert_aug distilbert_norm distilbert_aug_norm fusion fusion_aug`.

## Attack-example explorer

Build an offline review page using only Python's standard library:

```
python code/attack_explorer.py
```

Open `results/attack_explorer.html` in a browser. Filter by model, edit count,
or review status; compare highlighted original and attacked messages; expand
the Unicode details to inspect look-alike letters. Judge readability and meaning
preservation independently as Yes, No, or Unsure, and optionally add notes.
Both judgments must be filled for a review to count as complete.

Reviews save automatically in the browser when local storage is available.
Use **Export reviews (CSV)** to download all annotated examples, including partial
reviews, regardless of the current filters. Export before closing if browser
storage is unavailable, and before moving the HTML file or changing browsers.
The downloaded CSV includes stable example IDs, original text, attacked text,
judgments, notes and timestamps. Spreadsheet formula-like text is prefixed with
an apostrophe in the export. The original experiment CSVs are never modified.

The page displays available counts because successful examples are a selected,
potentially uneven sample, not a basis for estimating model evasion rates. Human
judgments must actually be collected before reporting readability findings.
Regenerate the page after the source CSV changes; IDs preserve reviews for
unchanged model/message pairs in the same browser and file location.

Optional paths: `python code/attack_explorer.py --input path/to/examples.csv --output path/to/explorer.html`.
Run focused checks with `python -m unittest discover -s tests -p "test_attack_explorer.py"`.

## Final-report contributions (December 9)

The current empirical report sections are in `Final_Report/sections/`:

- `introduction.tex`: imported from `muslim/intro-related-work-llm`; already
  states DistilBERT's look-alike recall as **27% to 73% across five seeds**.
  The underlying min/max in `results/seed_runs.csv` are 0.2653 and 0.7347;
  32.65% is only the original seed-42 result.
- `results.tex` and its four generated tables: imported from
  `shashank/results`, then reviewed for statistical and causal wording.
- `heldout_tricks.tex`: Sami's experiment description and interpretation
  framework, included by the Results section. **Measured results are still
  pending**; no `results/heldout_tricks.csv` was present in the checked branches.
- Drift has a visible placeholder for **Aakash**. The existing FLAN-T5-small
  subsection and its source CSVs are preserved, with a review placeholder
  for **Muslim**.

These are LaTeX section fragments for the team's final-report assembly;
the older `Group13_SMS_Spam_Study_Report.tex` remains the literature review.
From a final-report main file in `Final_Report/`, include
`sections/introduction` and `sections/results` in the appropriate order.
The Results section includes its own tables and held-out-tricks subsection.
Regenerate the four numeric tables with `python code/report_tables.py`.

### Results review and held-out-tricks status

**The Results review and held-out subsection draft are added; the held-out
experiment and numerical findings are not complete.**

- Reviewed `results.tex` and corrected statistical and causal overclaims,
  including treating small differences as automatically noise and presenting
  the digit-cue explanation for leetspeak as proven.
- Added `heldout_tricks.tex` and included it from `results.tex`. It describes
  withholding one trick during augmentation, testing on that excluded trick,
  and comparing recall with the all-tricks baseline.
- Added guidance for interpreting recall differences and a clearly labeled
  **Pending results---Sami** placeholder. The subsection makes no empirical
  claim that augmentation generalizes to unseen tricks.
- Checked all five available GitHub branches and all three pull requests on
  December 9, 2026; no held-out-trick measurements were found. No held-out
  training or evaluation was run as part of this report update.

To finish the held-out study, follow Task 2 in `TEAM_MESSAGE.md`: train
`distilbert --aug --exclude <trick>` for each of `homoglyph`, `leet`,
`separator` and `typo`, evaluate those runs alongside `distilbert_aug`, and
save the matched comparison in `results/heldout_tricks.csv`. Compare the
same attack strength and training seed, without normalization; do not
replace missing results with the five-seed study.

## Rules for the team

- Use the shared split in `data/split/`; never re-split.
- Every number in the poster or report must come from a CSV in `results/`.
- Work on a branch and open a pull request; do not push to `main` directly.
