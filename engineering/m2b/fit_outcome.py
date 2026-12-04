"""Fit the project's scenario-outcome baseline on independent episode summaries."""
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

ROOT = Path(__file__).resolve().parent

def feature_row(row):
    return [row["net_kg"], row["friction"], abs(row["sidehill_deg"]), abs(row["push_N"])]

def main():
    episodes = json.loads((ROOT / "episodes.json").read_text())
    train = [r for r in episodes if r["split"] == "train"]
    test = [r for r in episodes if r["split"] == "test"]
    assert set(r["seed"] for r in train).isdisjoint(r["seed"] for r in test)
    x = np.array([feature_row(r) for r in train])
    mean = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale == 0] = 1
    x = np.column_stack([np.ones(len(train)), (x - mean) / scale])
    y = np.array([r["passed"] for r in train], dtype=float)

    def loss(weights):
        z = x @ weights
        error = (np.logaddexp(0, z) - y * z).sum()
        gradient = x.T @ (expit(z) - y)
        gradient[1:] += weights[1:]
        return error + 0.5 * np.dot(weights[1:], weights[1:]), gradient

    fit = minimize(loss, np.zeros(x.shape[1]), jac=True, method="BFGS")
    if not fit.success:
        raise RuntimeError(fit.message)
    held = np.array([feature_row(r) for r in test])
    held = np.column_stack([np.ones(len(held)), (held - mean) / scale])
    predicted = expit(held @ fit.x) >= 0.5
    actual = np.array([r["passed"] for r in test])
    for name, mask in [("true positive", predicted & actual),
                       ("false positive", predicted & ~actual),
                       ("true negative", ~predicted & ~actual),
                       ("false negative", ~predicted & actual)]:
        print(f"{name}: {mask.sum()}")
    print("majority baseline correct:", np.sum(actual == (y.mean() >= 0.5)), "/", len(test))

if __name__ == "__main__":
    main()
