"""Workstream 6: deployment cost of each model.

Measures, for every trained model:
  size_mb          weights file size on disk
  cpu_ms_per_msg   median latency classifying ONE message on CPU (a phone or gateway
                   classifies messages one at a time as they arrive)
  gpu_ms_per_msg   same on GPU, neural models only

    python code/latency.py
"""
import os
import statistics
import sys
import time

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import neural  # noqa: E402
from common import RESULTS, WEIGHTS, load_split  # noqa: E402
from evaluate import Scorer, all_model_names  # noqa: E402

N = 200


def time_model(sc, texts):
    for t in texts[:10]:          # warm-up
        sc.predict([t])
    times = []
    for t in texts[:N]:
        t0 = time.perf_counter()
        sc.predict([t])
        times.append((time.perf_counter() - t0) * 1000)
    return round(statistics.median(times), 2)


def main():
    Xte, _ = load_split("test")
    rows = []
    for name in all_model_names():
        f = os.path.join(WEIGHTS, name + (".joblib" if os.path.exists(os.path.join(WEIGHTS, name + ".joblib")) else ".pt"))
        row = {"model": name, "size_mb": round(os.path.getsize(f) / 1e6, 1)}
        if f.endswith(".pt"):
            for dev in ("cpu", "cuda"):
                neural.DEVICE = dev
                sc = Scorer(name)
                row[f"{'cpu' if dev == 'cpu' else 'gpu'}_ms_per_msg"] = time_model(sc, Xte)
            neural.DEVICE = "cuda"
        else:
            row["cpu_ms_per_msg"] = time_model(Scorer(name), Xte)
        rows.append(row)
        print(row)
    pd.DataFrame(rows).to_csv(os.path.join(RESULTS, "latency.csv"), index=False)


if __name__ == "__main__":
    main()
