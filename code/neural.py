"""Workstream 2 (+ defense 2): neural models on the shared split.

Models
  charcnn      character-level CNN trained from scratch (Zhang et al. 2015 / Kim 2014 style)
  distilbert   fine-tuned DistilBERT, [CLS] vector -> linear classifier
  fusion       DistilBERT + CharCNN, char features projected to 768-d and added (Mishra and Joshi
               idea on a smaller backbone)
Flags
  --aug        defense 2, adversarial data augmentation: each epoch, half of the training spam
               is obfuscated with a random attack at a random strength (0.1 to 0.5)
  --norm       defense 1: run normalize() on every input, at train and test time

    python code/neural.py --model distilbert
    python code/neural.py --model distilbert --aug
    python code/neural.py --model fusion --aug --norm
    python code/neural.py --model distilbert --aug --exclude homoglyph   # held-out trick
    python code/neural.py --model distilbert --seed 1                    # extra seed

Saves weights/<run>.pt and appends clean val/test scores to results/clean_neural.csv.
Load a trained model for evaluation with load_model(run_name).
"""
import argparse
import json
import os
import random
import sys
import time

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from attacks import ATTACKS, perturb  # noqa: E402
from common import RESULTS, WEIGHTS, load_split, metrics, set_seed  # noqa: E402
from normalize import normalize  # noqa: E402

BERT = "distilbert-base-uncased"
MAX_TOK = 128
MAX_CHARS = 320
CHAR_VOCAB = 256
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


def char_ids(texts):
    """ASCII keeps its own id (1..127); any other code point (emoji, Cyrillic look-alikes)
    is hashed into 128..255. 0 is padding. So a homoglyph gets a DIFFERENT id from the Latin
    letter it imitates, which is exactly what the model has to cope with."""
    out = torch.zeros(len(texts), MAX_CHARS, dtype=torch.long)
    for i, t in enumerate(texts):
        ids = [ord(c) if ord(c) < 128 else 128 + ord(c) % 128 for c in t[:MAX_CHARS]]
        out[i, :len(ids)] = torch.tensor(ids)
    return out


class CharCNN(nn.Module):
    """Embed each character (32-d), run parallel 1-D convolutions of width 3, 4, 5,
    max-pool over time, and compress to a 128-d message vector."""

    def __init__(self, n_filters=128, out_dim=128):
        super().__init__()
        self.emb = nn.Embedding(CHAR_VOCAB, 32, padding_idx=0)
        self.convs = nn.ModuleList([nn.Conv1d(32, n_filters, k) for k in (3, 4, 5)])
        self.proj = nn.Linear(3 * n_filters, out_dim)
        self.drop = nn.Dropout(0.3)

    def forward(self, chars):
        x = self.emb(chars).transpose(1, 2)                      # (B, 32, L)
        pooled = [F.relu(c(x)).max(dim=2).values for c in self.convs]
        return F.relu(self.proj(self.drop(torch.cat(pooled, 1))))  # (B, 128)


class CharCNNClassifier(nn.Module):
    uses_bert = False

    def __init__(self):
        super().__init__()
        self.cnn = CharCNN()
        self.head = nn.Linear(128, 2)

    def forward(self, chars, **_):
        return self.head(self.cnn(chars))


class BertClassifier(nn.Module):
    uses_bert = True

    def __init__(self):
        super().__init__()
        from transformers import AutoModel
        self.bert = AutoModel.from_pretrained(BERT)
        self.drop = nn.Dropout(0.1)
        self.head = nn.Linear(768, 2)

    def cls(self, input_ids, attention_mask):
        return self.bert(input_ids=input_ids, attention_mask=attention_mask).last_hidden_state[:, 0]

    def forward(self, input_ids, attention_mask, **_):
        return self.head(self.drop(self.cls(input_ids, attention_mask)))


class FusionClassifier(BertClassifier):
    """[CLS] (768-d) + Linear(CharCNN 128-d -> 768-d), then classify. Character features can
    'repair' words that WordPiece shatters into meaningless pieces (e.g. 'fr33')."""

    def __init__(self):
        super().__init__()
        self.cnn = CharCNN()
        self.up = nn.Linear(128, 768)

    def forward(self, input_ids, attention_mask, chars, **_):
        h = self.cls(input_ids, attention_mask) + self.up(self.cnn(chars))
        return self.head(self.drop(h))


ARCH = {"charcnn": CharCNNClassifier, "distilbert": BertClassifier, "fusion": FusionClassifier}


class Wrapped:
    """Uniform interface used by evaluate.py: predict_proba(list[str]) -> P(spam)."""

    def __init__(self, model, tok, use_norm):
        self.model, self.tok, self.use_norm = model.eval(), tok, use_norm

    def batch(self, texts):
        if self.use_norm:
            texts = [normalize(t) for t in texts]
        b = {"chars": char_ids(texts).to(DEVICE)}
        if self.model.uses_bert:
            enc = self.tok(texts, truncation=True, max_length=MAX_TOK, padding=True, return_tensors="pt")
            b.update(input_ids=enc["input_ids"].to(DEVICE), attention_mask=enc["attention_mask"].to(DEVICE))
        return b

    @torch.no_grad()
    def predict_proba(self, texts, bs=128):
        out = []
        for i in range(0, len(texts), bs):
            with torch.autocast(DEVICE, enabled=DEVICE == "cuda"):
                logits = self.model(**self.batch(texts[i:i + bs]))
            out.append(F.softmax(logits.float(), 1)[:, 1].cpu().numpy())
        return np.concatenate(out) if out else np.zeros(0)

    def predict(self, texts):
        return (self.predict_proba(texts) >= 0.5).astype(int)


def augment(texts, labels, epoch, tricks=None):
    """Defense 2: obfuscate half of the spam with a random attack at strength 0.1-0.5.
    `tricks` limits which attacks are used (for the held-out-trick experiment)."""
    tricks = tricks or list(ATTACKS)
    rng = random.Random(1000 + epoch)
    out = []
    for t, y in zip(texts, labels):
        if y == 1 and rng.random() < 0.5:
            t = perturb(t, rng.choice(tricks), rng.choice([0.1, 0.25, 0.5]), seed=f"train{epoch}")
        out.append(t)
    return out


def load_model(run):
    cfg = json.load(open(os.path.join(WEIGHTS, f"{run}.json")))
    model = ARCH[cfg["model"]]().to(DEVICE)
    model.load_state_dict(torch.load(os.path.join(WEIGHTS, f"{run}.pt"), map_location=DEVICE))
    tok = None
    if model.uses_bert:
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(BERT)
    return Wrapped(model, tok, cfg["norm"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=list(ARCH), required=True)
    ap.add_argument("--aug", action="store_true")
    ap.add_argument("--norm", action="store_true")
    ap.add_argument("--epochs", type=int, default=None)
    ap.add_argument("--seed", type=int, default=42, help="random seed; non-default seeds add _s<seed> to the run name")
    ap.add_argument("--exclude", choices=list(ATTACKS), default=None,
                    help="with --aug: leave this trick out of training (held-out-trick experiment)")
    args = ap.parse_args()
    if args.exclude and not args.aug:
        ap.error("--exclude only makes sense with --aug")
    run = (args.model + ("_aug" if args.aug else "") + (f"_no{args.exclude}" if args.exclude else "")
           + ("_norm" if args.norm else "") + (f"_s{args.seed}" if args.seed != 42 else ""))
    tricks = [a for a in ATTACKS if a != args.exclude]
    set_seed(args.seed)

    Xtr, ytr = load_split("train")
    Xva, yva = load_split("val")
    Xte, yte = load_split("test")
    model = ARCH[args.model]().to(DEVICE)
    tok = None
    if model.uses_bert:
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(BERT)
    wrapped = Wrapped(model, tok, args.norm)

    epochs = args.epochs or (15 if args.model == "charcnn" else 4)
    bert_params = [p for n, p in model.named_parameters() if n.startswith("bert.")]
    other = [p for n, p in model.named_parameters() if not n.startswith("bert.")]
    opt = torch.optim.AdamW([{"params": bert_params, "lr": 3e-5},
                             {"params": other, "lr": 1e-3}], weight_decay=0.01)
    scaler = torch.amp.GradScaler(enabled=DEVICE == "cuda")
    bs = 32
    best_f1, best_state, t0 = -1, None, time.perf_counter()
    for ep in range(epochs):
        model.train()
        texts = augment(Xtr, ytr, ep, tricks) if args.aug else list(Xtr)
        order = np.random.permutation(len(texts))
        total = 0.0
        for i in range(0, len(order), bs):
            idx = order[i:i + bs]
            b = wrapped.batch([texts[j] for j in idx])
            y = torch.tensor(ytr[idx], device=DEVICE)
            with torch.autocast(DEVICE, enabled=DEVICE == "cuda"):
                loss = F.cross_entropy(model(**b), y)
            opt.zero_grad()
            scaler.scale(loss).backward()
            scaler.step(opt)
            scaler.update()
            total += loss.item() * len(idx)
        model.eval()
        val = metrics(yva, wrapped.predict(Xva))
        print(f"[{run}] epoch {ep + 1}/{epochs} loss {total / len(texts):.4f} val f1 {val['f1']:.4f} fpr {val['fpr']:.4f}")
        if val["f1"] > best_f1:   # keep the epoch with the best validation F1 (early stopping)
            best_f1 = val["f1"]
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
    train_s = time.perf_counter() - t0
    model.load_state_dict(best_state)
    torch.save(best_state, os.path.join(WEIGHTS, f"{run}.pt"))
    json.dump({"model": args.model, "aug": args.aug, "norm": args.norm, "epochs": epochs,
               "seed": args.seed, "exclude": args.exclude},
              open(os.path.join(WEIGHTS, f"{run}.json"), "w"))

    rows = []
    for split, X, y in (("val", Xva, yva), ("test", Xte, yte)):
        rows.append({"model": run, "split": split, "train_seconds": round(train_s, 1),
                     **{k: round(v, 4) for k, v in metrics(y, wrapped.predict(X)).items()}})
    print(rows[-1])
    path = os.path.join(RESULTS, "clean_neural.csv")
    old = pd.read_csv(path) if os.path.exists(path) else pd.DataFrame()
    if len(old):
        old = old[old.model != run]
    pd.concat([old, pd.DataFrame(rows)]).to_csv(path, index=False)


if __name__ == "__main__":
    main()
