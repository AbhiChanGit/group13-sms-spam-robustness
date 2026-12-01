# Group 13: message to the team

Part A is short enough to paste into the group chat. Part B is the task detail; it lives in the repo so the chat stays readable.

---

## Part A: paste this into the group chat

Hi all, quick update before tomorrow's poster (Tue Dec 1, we are Set A).

The professor's comment was that SMS spam is too easy and our project had no novelty. So we kept the topic but changed the question: **how badly do 99% accurate spam filters break when spammers disguise their words, and which defenses fix it?** The poster opens by agreeing with the professor using our own numbers, then shows what breaks.

The code is written, all 14 models are trained and the poster is done:
- Repo (private, I am adding you; send me your GitHub username): https://github.com/AbhiChanGit/group13-sms-spam-robustness
- Poster: `poster/Group13_Poster.pdf`
- How to present it, likely questions and answers: `poster/PRESENTER_NOTES.md`
- What is done and what is left: `ACTION_PLAN.md`
- Task details: `TEAM_MESSAGE.md` (Part B)

Headline: fine-tuned DistilBERT, our best clean model, catches only **33%** of spam once letters are swapped for look-alikes that are identical on screen. The fusion model we proposed in the study report did even worse (12% to 17%). Normalization plus adversarial training brings it back to 96%.

**Tonight, everyone:**
1. Read the poster PDF and send me corrections by 10 pm.
2. Read `poster/PRESENTER_NOTES.md` (about 45 minutes). Everyone presents about 2 minutes. Proposed split:
   - Panels 1 and 2 (clean spam is solved, the tricks): ____
   - Panel 3 (what we built): ____
   - Panel 4 (the curve): ____
   - Panel 5 (the table, leetspeak shortcut): ____
   - Panel 6 (adaptive attack): ____
   - Panels 7 and 8 (costs, takeaways, next steps): ____
   Reply with the panel you want.
3. Printed or on screen? I will confirm, then print tonight if needed.

**After tomorrow,** pick one task from Part B of `TEAM_MESSAGE.md` (first come, first served). Experiments done by **Dec 6**, report drafts by **Dec 7**, final review **Dec 9**, upload **Dec 11**.

---

## Part B: tasks for after the poster

### Before starting any task

```
git clone https://github.com/AbhiChanGit/group13-sms-spam-robustness.git
cd group13-sms-spam-robustness
pip install torch transformers scikit-learn pandas matplotlib joblib
git checkout -b <yourname>-<task>
python code/baselines.py                           # ~5 s, recreates the classical model weights
python code/neural.py --model distilbert           # ~1 min on GPU, 20-40 min on CPU
```

Weights are not in the repo (1.5 GB); you retrain only the models your task needs. Read `CLAUDE.md` first: it has the rules (one shared split, attacks on spam only, every number from a CSV). If you use Claude Code or another AI assistant, it reads `CLAUDE.md` automatically or you can point it there.

When done: commit your script changes and result CSVs (never `weights/`), push your branch, open a pull request, and post a 3 line summary in the chat: what you ran, the key number, where the CSV is.

### Task 1: Concept drift (needs a Kaggle or Mendeley login)

**Question:** do models trained on the 2011 UCI data still work on newer SMS spam?
1. Download one newer English SMS spam dataset: super_sms_dataset (Kaggle, 2012 to 2023) or the Mendeley "SMS Phishing Dataset for Machine Learning and Pattern Recognition" (2022, labels ham/spam/smishing; treat spam and smishing as y=1).
2. Convert to `data/drift/<name>.csv` with exactly two columns `text,y`. Drop exact duplicates and any message that also appears in the UCI data. Add a `data/drift/README.md` with the source URL, licence, and what you dropped.
3. Run `python code/evaluate.py --test data/drift/<name>.csv` (after training the models). It writes `results/external_<name>.csv`.

**Done when:** the CSV exists for all 14 models and the summary says which models degrade most. If no dataset is obtainable by Dec 4, say so; drift becomes future work.

### Task 2: Held-out tricks

**Question:** does adversarial augmentation generalise to tricks it never saw, or only memorise them?
1. For each trick in `homoglyph leet separator typo`: `python code/neural.py --model distilbert --aug --exclude <trick>` (about 1 min each on GPU).
2. `python code/evaluate.py distilbert_aug_nohomoglyph distilbert_aug_noleet distilbert_aug_noseparator distilbert_aug_notypo distilbert_aug`
3. Compare, for each model, recall on the excluded trick vs `distilbert_aug` on that trick. Save the comparison as `results/heldout_tricks.csv` (a small script, `code/heldout_table.py`, is fine).

**Done when:** the table exists and you can state in one sentence whether augmentation generalises.

### Task 3: Seeds (needs a GPU, or a lot of patience)

**Question:** are our differences real or noise? The test set has 98 spam.
1. For seeds 1 to 4 (seed 42 already exists) and models `distilbert`, `distilbert_aug_norm`, `fusion`, `charcnn`: `python code/neural.py --model <m> [--aug --norm] --seed <s>`.
2. `python code/evaluate.py <all new run names>` and `python code/adaptive.py <same names>`.
3. Write `code/seed_summary.py` that groups runs by model (strip the `_sN` suffix) and outputs mean and standard deviation of clean F1, recall under each trick at strength 1.0, and adaptive success at 8 edits, to `results/seed_summary.csv`.

**Done when:** `results/seed_summary.csv` exists; flag any poster claim the spread contradicts.

### Task 4: Error analysis and examples

**Question:** what do successful attacks look like, and what ham do the defenses block?
1. From `results/adaptive_examples.csv`, pick 4 to 6 striking examples (few edits, high-profile model fooled). Note which other models they also fool (`evaluate.Scorer(name).predict([text])`).
2. List the ham messages each defended model wrongly blocks on the clean test set (FPR cases) and say why (normalization side effect or model error).
3. Write it up as `results/error_analysis.md` with the examples verbatim.

**Done when:** the markdown file exists; the report's Discussion section will use it.

### Task 5: LLM zero-shot baseline (optional)

**Question:** does a general LLM resist the tricks better? (Hur et al. 2026 say yes, at a cost.)
1. Pick one model you can run (a small open model locally, or an API you already have). Prompt: classify as spam or ham, answer one word.
2. Run it on all 98 test spam clean and at strength 1.0 for each trick (`attacks.perturb_spam`), plus all 678 clean test ham for FPR.
3. Save to `results/llm_zero_shot.csv`; record latency per message, model name and the exact prompt.

**Done when:** the CSV exists with the prompt documented. Do not paste any private data into an API.

### Task 6: Report (everyone, one section each)

Use the IEEE LaTeX template in `Final_Report/` (study report) and the `Final project report(1).docx` instructions from Canvas (Abhishek will add them). Sections and owners:
- Introduction and Related Work (reuse and update the study report): ____
- Method (data, models, attacks, defenses, adaptive attack): ____
- Results (tables and figures from `results/`): ____
- Discussion, Limitations, Future Work: ____

Drafts by **Dec 7**, in `Final_Report/sections/<section>.tex`.

---

## Open question to answer in the report: why did the fusion model fail?

Hypothesis (not yet tested): during fine-tuning the DistilBERT branch dominates the summed features, so the character branch contributes little; and look-alike letters map to character ids never seen in training. Whoever finishes first can test it, for example by comparing the size of each branch's contribution on clean vs attacked spam.
