# Group 13 Action Plan: Answering "SMS spam is too simple"

Last updated Mon Nov 30, 2026. Course: Deep Learning (001), Fall 2026.

## Key dates

| Date | What |
|---|---|
| Tue Dec 1 | Group 13 (Set A) presents its poster |
| Thu Dec 3 | Group 13 attends as audience (attendance taken) |
| Sun Dec 6 | All remaining experiments finished |
| Mon Dec 7 | Report section drafts |
| Wed Dec 9 | Full review of report, code, poster |
| Fri Dec 11, 11:59pm | One upload per group: all code, trained weights, poster, final report |

## The professor's critique and our answer

The comment: SMS spam is very simple, the simplest model gets very high accuracy, no group contribution or novelty, one person could finish in a few hours.

Decision: keep the topic and change the question. We no longer ask "how accurate is our filter". We ask **"how badly do 99% accurate spam filters break when spammers obfuscate their messages, and which defenses actually help, at what cost?"** The poster opens by agreeing with the professor using our own numbers.

Claimed contributions:
1. A graded obfuscation test suite for SMS spam (look-alike letters, leetspeak, separators, typos, at 5 strengths).
2. A black-box adaptive attack that finds the fewest word edits to make caught spam pass as ham.
3. A defense comparison (normalization, adversarial augmentation, character features) that also measures cost: blocked ham, latency, model size.
4. (By Dec 11) a concept drift test on newer SMS data.

## Done (Nov 29 to Nov 30)

- [x] Reframed project and drafted the email to the professor (section "Email" below)
- [x] Data: UCI SMS Spam Collection downloaded; 403 exact duplicates removed; stratified 70/15/15 split saved in `data/split/` (5,171 messages, 98 spam in test)
- [x] Attack suite (`code/attacks.py`) and normalization defense (`code/normalize.py`), checked for side effects on clean ham
- [x] 6 classical baselines (`code/baselines.py`)
- [x] 8 neural models (`code/neural.py`): CharCNN, DistilBERT, fusion; with augmentation and/or normalization
- [x] Robustness evaluation of all 14 models x 5 attacks x 5 strengths (`code/evaluate.py`)
- [x] Adaptive attack, budget 8 edits (`code/adaptive.py`)
- [x] Latency and size (`code/latency.py`)
- [x] Poster built from the results (`poster/Group13_Poster.pptx` and `.pdf`)
- [x] Team message with task list and talk split (`TEAM_MESSAGE.md`)
- [x] Private GitHub repository with README

### Headline results (from `results/`)

| Finding | Number |
|---|---|
| Clean accuracy, char SVM (0.9 s training) | 99.2% |
| Clean F1, DistilBERT (best clean model) | 0.974 |
| DistilBERT spam caught, look-alike letters on every word | 33% |
| DistilBERT spam caught, separators on every word | 27% |
| Fusion model (our original plan), look-alike / separators | 17% / 12% |
| Adaptive attack evasion: SVM words / DistilBERT / fusion | 67% / 66% / 77% |
| Adaptive evasion: DistilBERT + aug / + aug + norm | 36% / 12% |
| Char SVM + norm: latency, size, adaptive evasion | 1.2 ms, 0.8 MB, 17% |
| DistilBERT: latency, size | 26.9 ms, 265 MB |

## Left to do

### Before the poster (tonight, Nov 30)

- [x] Abhishek: send the email to the professor (below)
- [ ] Abhishek: paste `TEAM_MESSAGE.md` into the group chat, add teammates to the GitHub repo
- [ ] Everyone: read the poster, send corrections tonight
- [ ] Everyone: prepare their 2 minute panel (see `poster/PRESENTER_NOTES.md`)
- [ ] Decide: printed poster or on screen. If printed, confirm size with the print shop and print tonight or early tomorrow

### After the poster (Dec 2 to Dec 6), one owner each

- [ ] **Drift test.** Download a newer SMS set (super_sms_dataset 2012 to 2023, or the Mendeley SMS Phishing Dataset 2022), save as `data/drift/<name>.csv` with columns `text,y`, evaluate all UCI trained models on it. Needs a Kaggle or Mendeley login.
- [ ] **Held-out tricks.** Retrain `distilbert --aug` with one trick removed from `augment()`, test on that trick. Shows whether augmentation generalises or memorises.
- [ ] **Seeds.** Retrain the main neural models with 5 seeds; report mean and spread. The test set has only 98 spam, so single-seed differences of 1 to 2 points are noise.
- [ ] **Error analysis.** Pick 4 to 6 examples from `results/adaptive_examples.csv`; inspect ham blocked by each defense.
- [ ] **LLM zero-shot baseline (optional).** Clean vs obfuscated test spam.
- [ ] **Why did the fusion fail?** Our hypothesis (not yet tested): the DistilBERT branch dominates the summed features during fine-tuning, so the character branch adds little; and look-alike letters map to character ids never seen in training. Test by checking the norm of each branch's contribution, or by training the fusion with augmentation only on the char branch.

### Report and upload (Dec 7 to Dec 11)

- [ ] Get `Final project report(1).docx` from Canvas into `Instructions/` and follow it
- [ ] IEEE report sections, one owner each: Introduction and Related Work (reuse study report), Method, Results, Discussion and Limitations
- [ ] Update poster numbers if seeds or drift change them (`python code/poster_data.py`, then `node poster/build_poster.js`)
- [ ] Choose which weights to upload (all 7 transformer variants are 1.5 GB; probably DistilBERT, DistilBERT + aug + norm, fusion, CharCNN, and the joblib baselines)
- [ ] Abhishek reviews everything before the single upload

## Risks

| Risk | Mitigation |
|---|---|
| Professor still rejects the topic | The email asks directly; the poster opens by conceding the point and shows a result the professor did not expect (the planned model fails). |
| Newer SMS dataset not obtainable | Drift goes to future work; obfuscation and adaptive results carry the project. |
| A teammate does not deliver | Every task reuses the shared split and scripts, so someone else can pick it up. |
| Numbers that were never run | Every number comes from a CSV in `results/`. |

## Email to the professor (send tonight)

> Subject: Group 13 final project: revised scope after your feedback
>
> Dear Professor,
>
> Thank you for your feedback on our study report. We agree that clean SMS spam classification is close to solved: our linear SVM on character n-grams reaches 99.2% accuracy after less than one second of training. We have revised the project so that this is our starting point rather than our goal.
>
> Our new question is how far such models fall when spammers obfuscate text (look-alike characters, leetspeak, inserted symbols, typos), and under an adaptive attack that searches for the smallest edits that flip a prediction. For example, fine-tuned DistilBERT, our best clean model, catches only 33% of spam once words use look-alike letters. We then compare defenses (input normalization, adversarial training, character features) by robustness gained, false positive rate and latency.
>
> Each of our six members owns one part: baselines, neural models, the obfuscation suite, the adaptive attack, drift and defenses, and deployment cost. We will present these results on December 1.
>
> Does this revised scope address your concern, or would you prefer a different direction?
>
> Best regards,
> Group 13
