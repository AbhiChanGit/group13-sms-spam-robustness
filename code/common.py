"""Shared helpers for Group 13: paths, data loading, the fixed split, and metrics.

Every other script imports from here so that all six workstreams use the same
train/val/test split and the same metric definitions.

Run directly to (re)build the split:
    python code/common.py
"""
import os
import random

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA_RAW = os.path.join(ROOT, "data", "raw", "SMSSpamCollection")
SPLIT_DIR = os.path.join(ROOT, "data", "split")
RESULTS = os.path.join(ROOT, "results")
WEIGHTS = os.path.join(ROOT, "weights")
SEED = 42

for d in (SPLIT_DIR, RESULTS, WEIGHTS):
    os.makedirs(d, exist_ok=True)


def set_seed(seed=SEED):
    random.seed(seed)
    np.random.seed(seed)
    try:
        import torch
        torch.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
    except ImportError:
        pass


def build_split():
    """Load the UCI file, drop exact duplicate messages, and split 70/15/15 stratified.

    Why drop duplicates: the raw collection repeats several hundred messages
    (mostly identical spam templates). If one copy lands in train and another
    in test, the test score measures memorisation, not generalisation.
    """
    df = pd.read_csv(DATA_RAW, sep="\t", header=None, names=["label", "text"],
                     quoting=3, encoding="utf-8")
    n_raw = len(df)
    df = df.drop_duplicates(subset="text").reset_index(drop=True)
    df["y"] = (df["label"] == "spam").astype(int)
    train, rest = train_test_split(df, test_size=0.30, stratify=df["y"], random_state=SEED)
    val, test = train_test_split(rest, test_size=0.50, stratify=rest["y"], random_state=SEED)
    for name, part in (("train", train), ("val", val), ("test", test)):
        part[["text", "y"]].to_csv(os.path.join(SPLIT_DIR, f"{name}.csv"), index=False)
    print(f"raw {n_raw} messages, {n_raw - len(df)} exact duplicates removed, {len(df)} kept")
    for name, part in (("train", train), ("val", val), ("test", test)):
        print(f"  {name:5s} {len(part):5d} messages, spam {part['y'].sum():4d} ({part['y'].mean():.1%})")


def load_split(name):
    path = os.path.join(SPLIT_DIR, f"{name}.csv")
    if not os.path.exists(path):
        build_split()
    df = pd.read_csv(path, keep_default_na=False)
    return df["text"].tolist(), df["y"].to_numpy()


def metrics(y_true, y_pred):
    """Spam is the positive class.

    recall = fraction of spam caught; fpr = fraction of ham wrongly blocked
    (the 'blocked ham' metric from Almeida et al.).
    """
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    ham = y_true == 0
    fpr = float((y_pred[ham] == 1).mean()) if ham.any() else float("nan")
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
        "fpr": fpr,
    }


if __name__ == "__main__":
    build_split()
