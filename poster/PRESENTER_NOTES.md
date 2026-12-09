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
Our contribution is the controlled comparison of models, attacks, defenses and deployment costs in this implementation. Prior work also studies robustness; we should not claim to be the first. Our DistilBERT-based adaptation of the fusion idea performed poorly under these attacks, which does not establish that every fusion architecture fails.

**Q2. "Why did six people need to do this?"**
Six separate workstreams: baselines, neural models, attack suite, adaptive attack, drift plus defenses, deployment cost. Still running by Dec 11: drift data, held-out tricks, seeds, LLM baseline.

**Q3. "Why did the fusion model fail when the paper says it is noise robust?"**
We have hypotheses, not a demonstrated cause. The transformer branch might dominate the combined features; character encoding and input truncation may also contribute. Branch ablations and length-controlled tests are needed. Our model adapts the fusion idea to DistilBERT, so this result is about our implementation and evaluation, not a direct replication of the published model.

**Q4. "Isn't augmentation cheating, since you train on the same tricks you test?"**
Training on obfuscated training messages is a valid defense; the limitation is that training and evaluation use the same attack families. The adaptive search also uses those families, so it does not test genuinely unseen tricks. For DistilBERT, augmentation alone allows 36% of initially caught spam to evade the adaptive attack; adding normalization reduces this to 12%. Held-out-trick evaluation is planned, not demonstrated in the current result files. The normalizer also shares mappings with the attack generator, which should be disclosed.

**Q5. "Is 98 test spam enough?"**
It supports an initial stress test, but not precise rankings between close models. One message is about one percentage point of recall. The large observed drop from 96% to 33% is compelling on this test set; we have not established statistical significance or generalization to other datasets. Multiple training seeds would measure training variability, while a larger independent test set and confidence intervals would address test-sample uncertainty. Those are different limitations.

**Q6. "Why do neural models catch 100% of leetspeak spam?"**
A possible explanation is reliance on digit-related spam cues, since leetspeak introduces digits. The current results do not establish that mechanism. We need controlled digit substitutions and tests on legitimate messages containing digits before making a causal claim. Perfect recall for one transformation alone does not demonstrate general robustness.

**Q7. "Why only attack spam, not ham?"**
Threat model: the spammer controls spam text; ordinary users do not try to fool the filter. So we measure spam caught under attack, and blocked ham on clean messages.

**Q8. "Would an LLM solve this?"**
Possibly; Hur et al. (2026) found commercial LLMs more robust under drift and attacks, but at about a second per message and an API dependency. We plan a zero-shot LLM baseline for the final report. Our cheap char SVM plus normalization runs in about 1 ms.

**Q9. "Can't the spammer just use a trick your normalizer doesn't know?"**
Yes. Both the fixed suite and adaptive search cover a limited set of transformations. The adaptive score is a useful additional stress test, not a guarantee against unseen attacks. We should test independently designed transformations and inspect whether normalization damages legitimate text.

**Q10. "Why remove duplicates?"**
Removing exact duplicates before splitting prevents identical message text from appearing in multiple splits. It does not rule out related templates or near-duplicate messages crossing the split. A follow-up should group similar campaigns or templates before splitting to assess that remaining risk.

---

## 5. Limitations: your presentation contribution

### Speaking version (about one minute)

> "Our results show that high clean accuracy can hide vulnerability to the attacks we tested, but there are limits to what we can conclude. First, the test set contains only 98 spam messages, and the reported models use a single training seed, so small differences should not be treated as reliable rankings. Second, augmentation and evaluation use the same attack families, and the normalizer shares mappings with the attack generator. Strong performance on these transformations does not prove protection against new tricks. Third, our attacks are synthetic: we have not systematically checked whether every edited message remains readable and preserves its meaning. Finally, we have not demonstrated performance on newer SMS data, and our speed measurements are local benchmarks. The next steps are independent attack tests, multiple training seeds, and a larger external test set."

### Report-ready discussion

**Dataset scope and uncertainty.** The current evaluation uses a single stratified split of the UCI SMS Spam Collection, with 98 spam messages in the test set. Small recall differences therefore depend on very few examples. The saved results do not report variability across training seeds or confidence intervals. Repeated training would quantify sensitivity to initialization and training order, but would not enlarge the test sample; a larger independent test set is also needed. Exact-text deduplication reduces direct leakage, but does not establish independence between related message templates. Generalization to newer campaigns, other languages, or other data sources remains untested in the current results.

**Overlap between attacks and defenses.** Augmentation draws from the same four transformation families used in evaluation. The normalizer also imports the attack generator's homoglyph mapping, although it adds some extra mappings. This is not, by itself, evidence of test-message leakage; it means that the evaluation favors defenses with knowledge of the tested transformations. The adaptive attack reuses these families and therefore does not resolve this limitation. Future evaluation should include held-out augmentation families and independently designed attacks outside both the augmentation rules and normalization mappings.

**Attack realism and search limits.** The synthetic transformations target eligible alphabetic words and have no systematic human check for readability or meaning preservation. Heavy obfuscation can increase message length and may interact with neural input truncation, so performance loss cannot automatically be attributed only to disrupted character or token representations. The adaptive attack assumes access to a numerical model score and permits up to eight edit steps, potentially editing a word more than once. It has no fixed query budget and greedily selects among generated candidates; it does not prove a minimum-edit attack or a worst-case robustness guarantee. Reported adaptive success is conditional on spam initially detected by each model, rather than all test spam.

**False positives and deployment costs.** Attacks modify spam only, so false-positive rates describe the available clean ham and do not establish behavior on noisy or multilingual legitimate messages. Normalization could alter such messages in unintended ways. Models are also compared at their existing decision thresholds rather than a shared false-positive target. A deployment comparison should select operating thresholds on validation data and evaluate the resulting tradeoff on held-out data. Recorded latency is a local median for single-message inference after warm-up, not a measurement of production throughput or tail latency. Recorded model size is the saved weights or pipeline file size, not total runtime memory or the full deployment package.

**Limits of explanatory claims.** The poor robustness of the implemented fusion model does not establish that fusion architectures are inherently unsuitable. Transformer-branch dominance and reliance on digit cues are hypotheses that require controlled ablations. Overall, the results support vulnerability and defense effectiveness under the specified evaluation, not universal robustness or a definitive deployment winner.

### Evidence and follow-up work

| Limitation | Evidence in this repository | Follow-up that would address it |
|---|---|---|
| Small test sample and unreported variability | `results/adaptive.csv` records 98 total spam; current result files contain no repeated-seed summaries | Repeat training on the shared split; separately report test uncertainty and evaluate a larger independent dataset |
| Possible template overlap | `code/common.py` removes exact duplicate text before a random stratified split | Audit near duplicates and evaluate a separately named template-grouped split |
| Shared attack knowledge | `code/neural.py` uses `ATTACKS` for augmentation; `code/normalize.py` imports `HOMOGLYPHS`; `code/adaptive.py` uses `ATTACKS` | Hold out augmentation families and test independent transformations outside the normalizer |
| Unvalidated realism and truncation | `code/attacks.py` generates edits; `code/neural.py` truncates character and token inputs | Review readability and meaning; compare length-controlled attacks and log truncation |
| Limited adaptive threat model | `code/adaptive.py` uses numerical scores and an edit budget, with variable query counts | Add a query budget and label-only evaluation; report overall post-attack recall alongside conditional evasion |
| Limited ham and cost evaluation | `code/evaluate.py` leaves ham unperturbed; `code/latency.py` measures warm single-message medians and file sizes | Test realistic noisy ham, matched-FPR operating points, target hardware, tail latency and runtime memory |

These are proposed follow-ups, not completed experiments. The existing study report is a background/literature review; the discussion above is ready to adapt into the empirical final report.

### If asked whether these limitations invalidate the project

> "They limit the scope of the conclusion. We observed substantial failures on controlled attacks and measured how defenses changed those outcomes. We still need broader testing before claiming that the same rankings hold for new attacks or live SMS traffic."

## Do not say

- Any number that is not on the poster or in `results/`.
- "Our model is state of the art." We are measuring robustness, not chasing accuracy.
- "The fusion model failed because X" as a fact. It is a hypothesis.
- "The adaptive attack proves worst-case robustness" or "finds the minimum edits." It is a bounded greedy search.
- "More training seeds solve the small-test-set problem." Training variability and test-sample uncertainty are separate.
- "Held-out tricks or newer-data evaluation are complete." No such results are present in the current result files.
