"""Fit a separate classifier for the close five trading sessions ahead."""
import joblib
import numpy as np
from sklearn.base import clone
from src.predictor import FEATURES, WEEKLY, evaluate, load_project, metrics, split, with_horizon


def main():
    daily, original, _ = load_project()
    weekly = with_horizon(daily, 5)
    train, test = split(weekly)
    assert train.NextDate.max() < test.Date.min()
    model = clone(original).fit(train[FEATURES], train.Target)
    model.psx_horizon_ = 5
    scored = evaluate(weekly, model)
    accuracy, balanced, baseline, matrix = metrics(scored)
    print(f"Train {len(train)} through {train.NextDate.max().date()} | Test {len(test)}")
    print(f"Accuracy {accuracy:.4%} | Balanced {balanced:.4%} | Baseline balanced {baseline:.4%}")
    print(f"Baseline accuracy {scored.Baseline.eq(scored.Target).mean():.4%}")
    print(matrix)
    joblib.dump(model, WEEKLY)
    np.testing.assert_array_equal(joblib.load(WEEKLY).predict(test[FEATURES]), scored.Prediction)


if __name__ == "__main__":
    main()
