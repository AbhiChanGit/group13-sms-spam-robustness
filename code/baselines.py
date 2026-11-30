"""Workstream 1: classical baselines on the shared split.

This file is the honest answer to "a simple model already gets very high
accuracy": we train the simplest reasonable models, time them, and report
their clean test scores. Every later model has to beat these on something
other than clean accuracy to be worth its cost.

Models (all scikit-learn pipelines, saved to weights/<name>.joblib):
  nb_word        CountVectorizer words + Multinomial Naive Bayes
  lr_word        TF-IDF words (1-2 grams) + Logistic Regression
  svm_word       TF-IDF words (1-2 grams) + Linear SVM        (Almeida et al. baseline)
  svm_char       TF-IDF character 2-5 grams + Linear SVM      (sees sub-word pieces)
  svm_word_norm  normalize() defense, then svm_word
  svm_char_norm  normalize() defense, then svm_char

    python code/baselines.py
"""
import os
import sys
import time

import joblib
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer
from sklearn.svm import LinearSVC

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import RESULTS, WEIGHTS, load_split, metrics, set_seed  # noqa: E402
from normalize import normalize_all  # noqa: E402


def build_models():
    word = lambda: TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=1)
    char = lambda: TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True, min_df=2)
    norm = lambda: FunctionTransformer(normalize_all)
    return {
        "nb_word": make_pipeline(CountVectorizer(), MultinomialNB()),
        "lr_word": make_pipeline(word(), LogisticRegression(C=10, max_iter=2000, class_weight="balanced")),
        "svm_word": make_pipeline(word(), LinearSVC(C=1.0, class_weight="balanced")),
        "svm_char": make_pipeline(char(), LinearSVC(C=1.0, class_weight="balanced")),
        "svm_word_norm": make_pipeline(norm(), word(), LinearSVC(C=1.0, class_weight="balanced")),
        "svm_char_norm": make_pipeline(norm(), char(), LinearSVC(C=1.0, class_weight="balanced")),
    }


def main():
    set_seed()
    Xtr, ytr = load_split("train")
    Xva, yva = load_split("val")
    Xte, yte = load_split("test")
    rows = []
    for name, model in build_models().items():
        t0 = time.perf_counter()
        model.fit(Xtr, ytr)
        train_s = time.perf_counter() - t0
        joblib.dump(model, os.path.join(WEIGHTS, f"{name}.joblib"))
        for split, X, y in (("val", Xva, yva), ("test", Xte, yte)):
            rows.append({"model": name, "split": split, "train_seconds": round(train_s, 2),
                         **{k: round(v, 4) for k, v in metrics(y, model.predict(X)).items()}})
        print(f"{name:14s} trained in {train_s:5.2f}s  test {rows[-1]}")
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(RESULTS, "clean_baselines.csv"), index=False)
    print(out[out.split == "test"].to_string(index=False))


if __name__ == "__main__":
    main()
