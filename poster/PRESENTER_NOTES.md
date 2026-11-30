# Poster presenter notes (fast prep)

Total prep time: about 45 minutes. Do it in this order.

| Step | Time | What |
|---|---|---|
| 1 | 5 min | Memorise the 30 second pitch below, out loud, twice |
| 2 | 15 min | Read the 8 concepts; for each, say the one line answer out loud without looking |
| 3 | 10 min | Walk the poster panel by panel with the "one number" for each |
| 4 | 15 min | Answer the 10 likely questions out loud; these are where you win or lose |

---

## 1. The 30 second pitch (memorise)

> "You can get 99% on SMS spam with a linear model in under a second, so clean accuracy is not the interesting question. We asked what happens when spammers disguise their words, the way real spam does. Our best clean model, DistilBERT, drops from catching 96% of spam to 33% when letters are swapped for look-alikes that are identical on screen. The fusion model from our own study report did even worse. Simple input normalization plus adversarial training brings robustness back to 96%, and a tiny character-level SVM with normalization does almost as well at one millisecond per message."

If someone has only 10 seconds: **"99% accurate spam filters miss two thirds of spam once the spammer swaps in look-alike letters. We measured which defenses fix it and what they cost."**

---

## 2. Concepts you must be able to say in one line

**Recall (spam caught).** Of all spam messages, the share the model flagged. Our main metric under attack, because the attacker only edits spam.

**False positive rate (ham blocked).** Of all normal messages, the share wrongly blocked. Matters because blocking a real message (a bank code, a family text) is worse than letting one spam through. Our best models block 0.15% of ham: 1 of the 678 test ham messages.

**Homoglyph / look-alike letter.** A character from another alphabet that looks the same, like Cyrillic `о` for Latin `o`. Humans read the word normally; the computer sees a completely different character code.

**Why DistilBERT breaks on it (we checked the tokenizer).** DistilBERT splits text into known word pieces from a fixed vocabulary. `FREE prize claim` becomes `free, prize, claim`. With look-alikes it becomes `fr, ##e, ##ε, р, ##rize, cl, ##a, ##і, ##m`: the spam words simply disappear, and the model has never seen those pieces in spam during training.

**Character n-grams.** Instead of whole words, the SVM counts every 2 to 5 letter chunk (`fre`, `ree`, `priz`). One swapped letter destroys a word but only a few of its chunks, so most evidence survives. That is why the char SVM degrades gracefully.

**Input normalization (defense 1).** A cleaning step before the model: map look-alikes back to Latin, join `f.r.e.e` into `free`, decode leetspeak `fr33` to `free`. Cheap, no training. Risk: it can rewrite real text (we made it skip phone numbers and text-speak like `4get`, `2nite`).

**Adversarial augmentation (defense 2).** During training, half the spam is randomly obfuscated each epoch, so the model learns that `FR33` is still spam. Weakness: it learns the specific tricks it was shown.

**Adaptive black-box attack.** Simulates a smart spammer who can only see the filter's score: try every word with every trick, keep the edit that lowers the spam score most, repeat until the message passes as ham or 8 edits are used. "Black box" means no access to the model's weights.

---

## 3. Walk the poster: one number per panel

| Panel | Say | The one number |
|---|---|---|
| 1. Clean spam is solved | "We agree with the critique, here is the proof" | 99.2% accuracy, 0.9 s training |
| 2. Spammers do not send clean text | Point at the look-alike row: "These two lines look identical. They are not." | 4 tricks x 5 strengths |
| 3. What we built | 14 models, attacks only on spam, duplicates removed before the split | 403 duplicates removed |
| 4. Curve | "Word models and DistilBERT fall off a cliff; character models and normalized models stay flat" | DistilBERT 96% to 33% |
| 5. Table | Red = dropped more than 25 points. Point out the leet column (see Q6) | Fusion 12% under separators |
| 6. Adaptive attack | "The worst case matters for security, not the average" | 77% of fusion's caught spam evades |
| 7. Costs | "The robust cheap option exists" | 1.2 ms and 0.8 MB vs 26.9 ms and 265 MB |
| 8. Takeaways | Next steps by Dec 11 | drift, held-out tricks, 5 seeds |

---

## 4. Likely questions and answers

**Q1. "So what is new? This is still SMS spam."**
The reviewed SMS papers all report clean test splits. We contribute a graded obfuscation benchmark, an adaptive attack, and a defense comparison that also measures cost. And a negative result: the fusion architecture published as "noise robust" was the least robust model under our attacks.

**Q2. "Why did six people need to do this?"**
Six separate workstreams: baselines, neural models, attack suite, adaptive attack, drift plus defenses, deployment cost. Still running by Dec 11: drift data, held-out tricks, seeds, LLM baseline.

**Q3. "Why did the fusion model fail when the paper says it is noise robust?"**
Honest answer: we have a hypothesis, not proof yet. The DistilBERT branch probably dominates the summed features during fine-tuning, so the character branch contributes little; also look-alike letters map to character ids never seen in training. We are testing this before the final report. Also, the original paper never tested on an obfuscated set.

**Q4. "Isn't augmentation cheating, since you train on the same tricks you test?"**
Partly, yes, and that is why we also run the adaptive attack and the held-out trick experiment. Augmentation alone still lets 36% through under the adaptive attack. Augmentation plus normalization: 12%.

**Q5. "Is 98 test spam enough?"**
No, and the poster says so: one message is about one point of recall. The large effects (96% to 33%) are far beyond that noise; small differences between defenses are not. We are adding 5 seeds.

**Q6. "Why do neural models catch 100% of leetspeak spam?"**
Digits are already a strong spam signal in this data (prices, phone numbers, short codes), so turning letters into digits makes a message look more like spam. That is a shortcut, not robustness: a filter that blocks anything with digits would also block real messages.

**Q7. "Why only attack spam, not ham?"**
Threat model: the spammer controls spam text; ordinary users do not try to fool the filter. So we measure spam caught under attack, and blocked ham on clean messages.

**Q8. "Would an LLM solve this?"**
Possibly; Hur et al. (2026) found commercial LLMs more robust under drift and attacks, but at about a second per message and an API dependency. We plan a zero-shot LLM baseline for the final report. Our cheap char SVM plus normalization runs in about 1 ms.

**Q9. "Can't the spammer just use a trick your normalizer doesn't know?"**
Yes. Normalization is an arms race; that is why we combine it with training-time augmentation and character features, and why the adaptive attack, not the fixed suite, is the honest score.

**Q10. "Why remove duplicates?"**
The dataset repeats 403 messages, mostly spam templates. Without removing them, copies end up in both train and test and the test score measures memorisation.

---

## Do not say

- Any number that is not on the poster or in `results/`.
- "Our model is state of the art." We are measuring robustness, not chasing accuracy.
- "The fusion model failed because X" as a fact. It is a hypothesis.
