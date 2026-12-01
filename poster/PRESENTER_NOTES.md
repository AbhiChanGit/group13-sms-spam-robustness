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

---

# Panel by panel notes

Each presenter has about 2 minutes. Structure for every panel: **point at something, say one number, say why it matters, hand off.** Speak to the visitor, not the poster.

## Panels 1 and 2: the setup

- **Message:** "We agree with the critique. Clean SMS spam is solved. Real spam is not clean."
- **Point at:** the three red numbers (99.2%, 0.9 s, 99.4%), then the look-alike row in the example table.
- **Say:** "A linear model trained in under a second gets 99.2%. DistilBERT gets 99.4%. Another tenth of a percent is not a research question. But spammers disguise words. These two lines (original and look-alike) are identical to you. To the model, half the letters are from the Cyrillic alphabet."
- **Threat model in one line:** the spammer edits spam only; normal messages are never touched.
- **Hand off:** "So we built an attack suite and 14 models to test."

## Panel 3: what we built

- **Message:** a careful experiment, not one model on one split.
- **Say:** dataset has 403 exact duplicates; we removed them before splitting so the test set cannot be memorised. 14 models from Naive Bayes to DistilBERT. 4 tricks, 5 strengths. An adaptive attack. Two defenses: normalization (clean the text first) and augmentation (train on disguised spam).
- **Likely question:** "Why these four tricks?" They are the ones real spam uses and they hit different weaknesses: look-alikes change characters, separators break words apart, leetspeak swaps letters for digits, typos change spelling.
- **Hand off:** "Here is what happened when we turned the attack up." (to panel 4)

## Panel 4: the curve (Abhishek)

**Script (about 2 minutes):**

> "This chart shows the share of spam each model still catches, as we give more and more words look-alike letters. Left is clean, right is every word disguised.
>
> Look at the orange line. That is DistilBERT, our best clean model. It starts at 96% of spam caught. At half the words it is down to 71%, and with every word disguised it catches only 33%. Two thirds of the spam gets through, and a human reading the message would see nothing different.
>
> The purple line is worse. That is the DistilBERT plus character CNN fusion we proposed in our study report, based on a paper that called it noise robust. It ends at 17%.
>
> Why does DistilBERT fail? It reads text as word pieces from a fixed vocabulary. 'FREE prize claim' becomes three known pieces: free, prize, claim. With look-alike letters the same words become nine fragments like 'fr', 'ε', 'rize', 'cl'. The spam words simply vanish, and it never saw those fragments in training.
>
> Now the flat lines at the top. Teal is a plain linear SVM on character chunks with our normalization step: 95% at every level. Blue is DistilBERT with normalization and adversarial training: 96% at every level. And the black line, a tiny character CNN with no defense at all, barely moves: 93% to 92%.
>
> So the lesson of this panel: the model that wins on clean data is not the model that survives an attacker."

**Numbers to know (look-alike letters, spam caught at 0 / 10 / 25 / 50 / 100% of words):**

| Line | Values |
|---|---|
| DistilBERT (orange) | 96, 91, 82, 71, **33** |
| Fusion (purple) | 95, 90, 86, 70, **17** |
| SVM words (red) | 89, 89, 90, 84, **55** |
| CharCNN (black) | 93, 93, 93, 93, 92 |
| SVM char + norm (teal) | 95 flat |
| DistilBERT + aug + norm (blue) | 96 flat |

**Questions you may get on panel 4:**
- *"Why does the red line go up at 25%?"* 89.8 vs 88.8 is one message out of 98. Noise, not an effect.
- *"Why is the char CNN robust without any defense?"* It reads raw characters, so a look-alike changes one input out of many; and it learned from many short, misspelled SMS messages. (Do not overclaim: we have one seed.)
- *"Why does normalization make the line perfectly flat?"* Normalization maps every look-alike back to Latin before the model sees it, so for this trick the model sees the original message. That is also its weakness: a look-alike not in our map gets through. That is why panel 6 uses an adaptive attack.
- *"Why only show look-alike letters here?"* It is the most realistic trick (invisible to a human). The next panel shows all four.

**Hand off to panel 5:** "That was one trick. Here is every model against every trick."

## Panel 5: the table (Abhishek)

**Script (about 2 minutes):**

> "Each cell is the share of spam caught when every word is hit by that trick. First column is clean, for comparison. Red means the model lost more than 25 points.
>
> Three patterns.
>
> First, the word-based models, Naive Bayes and the word SVM, are red almost everywhere. They lose 30 to 50 points under every trick. They know words, and every trick turns known words into unknown ones.
>
> Second, look at the separators column, where we write f.r.e.e or f r e e. Even the character SVM falls from 95% to 47% there. It counts 2 to 5 letter chunks inside each word, and separators leave no chunk of real letters. DistilBERT drops to 27% and the fusion to 12%.
>
> Third, the bottom two rows. Adversarial augmentation alone gets DistilBERT to 100% on three tricks but only 68% on typos. Augmentation plus normalization is the only DistilBERT that stays at 96% or more on every column.
>
> One warning about the leet column: every neural model catches 100%. That is not robustness. Digits are already a strong spam signal in this data, prices, phone numbers, short codes, so turning letters into digits makes a message look more like spam. A filter that blocks anything with digits would also block real messages."

**Numbers to know (spam caught at full strength):**

| Model | clean | look-alike | leet | separ. | typo | mixed |
|---|---|---|---|---|---|---|
| Naive Bayes (words) | 90 | 61 | 61 | 59 | 65 | 59 |
| SVM (words) | 89 | 55 | 54 | 48 | **39** | 51 |
| SVM (char n-grams) | 95 | 87 | 96 | **47** | 89 | 85 |
| SVM (char) + norm | 95 | 95 | 95 | 94 | 89 | 94 |
| CharCNN | 93 | 92 | 100 | 85 | 93 | 97 |
| DistilBERT | 96 | **33** | 100 | **27** | 58 | 77 |
| Fusion | 95 | **17** | 100 | **12** | 41 | 46 |
| DistilBERT + aug | 94 | 100 | 100 | 100 | **68** | 100 |
| DistilBERT + aug + norm | 96 | 96 | 100 | 97 | 96 | 99 |

**Questions you may get on panel 5:**
- *"Why does DistilBERT + aug drop on typos when typos were in its training?"* It was trained on tricks applied to 10 to 50% of words; the test hits 100%. It learned the tricks at the strengths it saw. Good evidence that augmentation memorises rather than generalises; the held-out trick experiment will test this directly.
- *"Normalization can't fix typos, so why is aug + norm at 96% on typos?"* Honest answer: the combination works better than either alone (aug 68%, norm 63%), but we have one seed and 98 test spam. We are rerunning with 5 seeds before the report.
- *"Why is DistilBERT's mixed column (77%) higher than its look-alike or separator columns?"* Mixed picks a random trick per word, and about a quarter of words get leetspeak, which adds the digit shortcut back in.
- *"Why do word models lose so much on typos (SVM 39%)?"* A misspelled word is a word the model never saw, so its feature is simply missing. Normalization does not fix spelling: SVM words + norm is still 39% on typos.
- *"What does 'every eligible word' mean?"* Every word of 3 or more letters. For look-alikes, about half of the swappable letters in each word are replaced.

**Hand off to panel 6:** "Those are fixed tricks at random positions. A real spammer would aim. That is the adaptive attack."

## Panel 6: adaptive attack

- **Message:** the worst case is what matters for security.
- **Say:** the attacker sees only the spam score. For each caught spam message, try every word with every trick, keep the edit that lowers the score most, stop when it passes as ham, at most 8 edits.
- **Numbers:** word SVM 67% evaded, DistilBERT 66%, fusion **77%**. Defended: char SVM + norm 17%, CharCNN 13%, DistilBERT + aug + norm **12%**. Augmentation alone still 36%.
- **Why it matters:** panel 5's 100% scores for augmented models were against random tricks; an aiming attacker still gets 36% through.
- **Likely question:** "Is 8 edits realistic?" A typical test spam has about 18 words of 3+ letters (middle half: 16 to 20), so 8 edits is under half the message and it stays readable. When the attack works it needs 3.3 to 5.5 edits on average, depending on the model.

## Panel 7: costs

- **Message:** robustness does not require a big model.
- **Point at:** char SVM + norm row vs DistilBERT row.
- **Say:** char SVM + norm: F1 0.969, blocks 0.15% of ham (1 of 678), 1.2 ms per message on CPU, 0.8 MB. DistilBERT: F1 0.974, same ham blocked, 26.9 ms, 265 MB. On a phone or an SMS gateway handling millions of messages, that is a 20x speed and 300x size difference.
- **Likely question:** "Then why use DistilBERT at all?" Best clean F1, and with aug + norm the lowest adaptive evasion (12% vs 17%). The trade-off is the result.

## Panel 8: takeaways and next steps

- **Say the four takeaways in one breath:** clean accuracy hides fragility; the fusion model we planned did not help; augmentation alone is not enough, normalization plus augmentation is; small character models can be enough.
- **Next by Dec 11:** drift test on newer SMS data, tricks held out of training, LLM zero-shot baseline, 5 seeds.
- **Close:** "Our original plan would have shipped the least robust model. Measuring under attack is what caught it."
