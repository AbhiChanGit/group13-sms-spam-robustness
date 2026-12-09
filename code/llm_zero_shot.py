"""Evaluate FLAN-T5-small locally on the shared test split.

Install torch, transformers, sentencepiece, pandas and scikit-learn.
Run python code/llm_zero_shot.py [--model-dir PATH]. A local directory
should contain the named Hugging Face revision. No SMS is sent to a service.
"""
import argparse
import os
from pathlib import Path
from time import perf_counter

import pandas as pd
import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

from attacks import ATTACKS_ALL, perturb_spam
from common import RESULTS, load_split, metrics

MODEL = "google/flan-t5-small"
REVISION = "0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab"
PROMPT = "Classify this SMS as spam or ham. Answer with one word: spam or ham.\nSMS: {text}\nAnswer:"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir")
    args = parser.parse_args()
    torch.set_num_threads(2)
    source = args.model_dir or MODEL
    tokenizer = AutoTokenizer.from_pretrained(source, revision=REVISION)
    model = AutoModelForSeq2SeqLM.from_pretrained(source, revision=REVISION).cpu().eval()
    labels = tokenizer(["ham", "spam"], padding=True, return_tensors="pt").input_ids
    labels[labels == tokenizer.pad_token_id] = -100

    @torch.inference_mode()
    def predict(text):
        inputs = tokenizer(PROMPT.format(text=text), return_tensors="pt")
        # Score each complete allowed answer, including the end token. Encode the SMS once.
        encoded = model.encoder(**inputs).last_hidden_state
        logits = model(encoder_outputs=(encoded.expand(2, -1, -1),),
                       attention_mask=inputs.attention_mask.expand(2, -1),
                       labels=labels, use_cache=False).logits
        loss = torch.nn.functional.cross_entropy(logits.transpose(1, 2), labels, reduction="none")
        return int(loss.sum(dim=1).argmin())

    texts, targets = load_split("test")
    predict("This is a warm-up message.")
    rows = []
    clean_predictions = []
    summaries = []
    for condition in ["clean", *ATTACKS_ALL]:
        clean = condition == "clean"
        inputs = texts if clean else perturb_spam(texts, targets, condition, 1.0, seed=0)
        predictions = [] if clean else clean_predictions.copy()
        times = []
        for index, (sms, target) in enumerate(zip(inputs, targets)):
            if not clean and target == 0:
                continue  # Reuse clean ham predictions in every condition.
            start = perf_counter()
            prediction = predict(sms)
            elapsed = (perf_counter() - start) * 1000
            times.append(elapsed)
            rows.append(dict(condition=condition, test_row=index, y=int(target),
                             prediction=prediction, latency_ms=elapsed))
            if clean:
                predictions.append(prediction)
            else:
                predictions[index] = prediction
        if clean:
            clean_predictions = predictions
        summaries.append(dict(model=MODEL, revision=REVISION, prompt=PROMPT,
                              decoding="maximum complete label likelihood (ham, spam); includes EOS",
                              device="cpu", torch_threads=torch.get_num_threads(),
                              condition=condition, strength=float(not clean), seed=0,
                              n_spam=int(sum(targets)), n_ham=len(targets)-int(sum(targets)),
                              n_timed=len(times), mean_latency_ms=sum(times)/len(times),
                              **metrics(targets, predictions)))
        print(f"{condition}: {len(times)} inferences", flush=True)

    for name, records in (("llm_zero_shot_predictions", rows), ("llm_zero_shot", summaries)):
        path = Path(RESULTS) / f"{name}.csv"
        temp = path.with_suffix(".csv.tmp")
        pd.DataFrame(records).to_csv(temp, index=False, lineterminator="\n")
        os.replace(temp, path)


if __name__ == "__main__":
    main()
