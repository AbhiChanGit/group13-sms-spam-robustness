# Message to Group 13 (paste into the group chat)

Hi all,

The professor's comment on our study report was that SMS spam is too easy (a simple model gets very high accuracy), that we showed no novelty, and that one person could finish it in a few hours. We present our poster **tomorrow, Tue Dec 1** (we are in Set A), and the final upload (code, weights, poster, report) is due **Dec 11**.

We are keeping the topic but changing the question. We are no longer asking "how accurate is our spam filter". We are asking **"how badly do 99%-accurate spam filters break when spammers obfuscate their messages, and which defenses actually help?"** The poster opens by agreeing with the professor, using our own numbers, and then shows what breaks.

**What is already built and run** (folder `DL/Project/code`, results in `DL/Project/results`):

- Shared data split of the UCI SMS Spam Collection (403 exact duplicates removed before splitting so the test set is not memorised; 70/15/15).
- Six classical baselines. A linear SVM on character n-grams gets 99.23% accuracy and F1 0.969 after **0.9 seconds** of training. That is the professor's point, measured.
- DistilBERT, CharCNN, and DistilBERT plus CharCNN fusion, each also trained with adversarial augmentation and/or a normalization defense.
- An obfuscation suite (look-alike Unicode letters, leetspeak `fr33`, separators `f.r.e.e`, typos) applied to spam at increasing strength.
- An adaptive black-box attack that searches for the fewest word edits that flip a spam prediction to ham.
- Latency and model size measurements.

**Headline results** (all in `results/`, poster at `poster/Group13_Poster.pdf`):
- DistilBERT has the best clean F1 (0.974) but catches only **33%** of spam once words get look-alike letters, and **27%** with separators.
- The DistilBERT plus CharCNN fusion from our study report is the *least* robust model (17% and 12%), and the adaptive attack gets **77%** of its caught spam through. Our original plan would have failed; that is a finding, not an embarrassment.
- Adversarial augmentation alone still lets the adaptive attack through 36% of the time. Augmentation plus normalization: 96% or more caught under every trick, 12% adaptive evasion.
- A character SVM plus normalization is nearly as robust at about 1 ms per message and under 1 MB, versus 26 ms and 265 MB for DistilBERT.

## What I need from each of you

Reply with which one you take. First come, first served.

1. **Drift dataset (needs a Kaggle/Mendeley login).** Download a newer SMS spam set: super_sms_dataset (2012 to 2023) or the Mendeley "SMS Phishing Dataset for Machine Learning and Pattern Recognition" (2022). Save it as a CSV with columns `text,y` (y=1 spam) in `data/drift/`. Then we test our UCI-trained models on it. This is the "concept drift" result.
2. **Held-out attack experiment.** Retrain `distilbert --aug` with one attack family removed from training (for example no homoglyphs) and test on that family. This answers "does augmentation only work on tricks it has seen?" Small change in `code/neural.py` (`augment()` uses `ATTACKS`).
3. **Error analysis and examples.** Go through `results/adaptive_examples.csv` and `results/robustness.csv`, and pick 4 to 6 striking examples (original spam, obfuscated version, which models were fooled). Also look at the false positives (ham wrongly blocked) for each defense. These go on the poster and in the report.
4. **LLM zero-shot comparison (optional).** Run a small open model or an API model zero-shot on the clean and obfuscated test spam (98 spam + a sample of ham). Hur et al. found LLMs robust; do we see that too?
5. **Report sections.** Using the IEEE template from the study report: Introduction and Related Work (update from the study report), Method (data, models, attacks, defenses), Results, Discussion. One owner per section, drafts by **Dec 7**.
6. **Presentation tomorrow (everyone).** Read the Nature poster article linked on Canvas. Suggested split, about 2 minutes each:
   - Panels 1 and 2: clean spam is solved; spammers obfuscate (show the look-alike row: it looks identical)
   - Panel 3: what we built (data dedup, 14 models, attack suite, defenses)
   - Panel 4: the curve, DistilBERT and fusion collapse
   - Panel 5: the table, and why leetspeak is a shortcut, not robustness
   - Panel 6: adaptive attack
   - Panels 7 and 8: cost of each defense, takeaways, what comes by Dec 11

   Expect the question "what is new here?". Answer: a graded obfuscation benchmark and an adaptive attack for SMS spam, plus a defense comparison that also measures cost (blocked ham, latency, size). The reviewed papers test on clean splits only. Also expect "is 98 test spam enough?": no, one message is about one point of recall; 5 seeds and the drift set come by Dec 11.

## How to run the code

```
pip install torch transformers scikit-learn pandas matplotlib joblib
python code/common.py          # builds the split
python code/baselines.py       # 6 classical models, ~5 s
python code/neural.py --model distilbert [--aug] [--norm]   # ~1 min each on a GPU
python code/evaluate.py        # robustness curves for every trained model
python code/adaptive.py        # adaptive attack
python code/latency.py         # speed and size
```

Rule for the poster and report: **every number must come from a CSV in `results/`**. No numbers from memory or copied from papers unless cited as theirs.

Timeline: poster done (please read it tonight and send corrections), present Dec 1, experiments done Dec 6, report drafts Dec 7, final review Dec 9, upload Dec 11.

Abhishek
