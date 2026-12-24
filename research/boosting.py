"""Train boosted trees to tell winning numbers from random ones.

Trained on Magnum and Da Ma Cai draws before 2018, tested on Da Ma Cai since.
AUC 0.5 is guessing. The second run plants a weak pattern (3% of prizes repeat
a number from the last 40 draws) to show that the model can find one.

    pip install scikit-learn
    python -m research.boosting
"""

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score

from fourd.data import load
from fourd.lenses import DIGITS, N

START, NEGATIVES, WINDOWS = 700, 230, (40, 160, 640)
FAMILY = np.sort(DIGITS, axis=1) @ [1000, 100, 10, 1]  # same for all orderings of the digits


def examples(history, rng, planted: bool):
    """Features from earlier draws for the 23 winners and 230 random numbers of each draw."""
    complete = (history.codes >= 0).all(axis=1)
    codes, dates = history.codes[complete].astype(int), history.dates[complete]
    total, family, last = np.zeros(N), np.zeros(N), np.full(N, -1)
    recent = {w: np.zeros(N) for w in WINDOWS}
    digits = np.ones((4, 10))
    features, labels = [], []
    for t, draw in enumerate(codes):
        if planted and t > 50:
            for slot in np.flatnonzero(rng.random(23) < 0.03):
                draw[slot] = rng.choice(codes[t - 40:t].ravel())
        if t >= START:
            q = np.r_[draw, rng.integers(0, N, NEGATIVES)]
            rate = np.log(digits / digits.sum(1, keepdims=True) * 10)
            previous = np.bincount(DIGITS[codes[t - 1]].ravel(), minlength=10)
            features.append(np.c_[
                DIGITS[q], total[q] / t, *(recent[w][q] for w in WINDOWS), t - last[q], family[FAMILY[q]],
                sum(rate[k][DIGITS[q, k]] for k in range(4)), DIGITS[q].sum(1),
                previous[DIGITS[q]].sum(1), np.full(len(q), dates[t].day_of_week)])
            labels.append(np.r_[np.ones(23), np.zeros(NEGATIVES)])
        np.add.at(total, draw, 1)
        np.add.at(family, FAMILY[draw], 1)
        last[draw] = t
        for w, count in recent.items():
            np.add.at(count, draw, 1)
            if t >= w:
                np.add.at(count, codes[t - w], -1)
        for k in range(4):
            np.add.at(digits[k], DIGITS[draw, k], 1)
    return np.array(features), np.array(labels), dates[START:]


def main() -> None:
    for planted in (False, True):
        rng = np.random.default_rng(3)
        x, y, dates = examples(load('damacai'), rng, planted)
        extra_x, extra_y, _ = examples(load('magnum').before('2018-01-01'), rng, planted)
        test = dates >= '2018-01-01'
        flat = x.shape[-1]
        model = HistGradientBoostingClassifier(
            max_iter=150, learning_rate=0.04, max_leaf_nodes=15, min_samples_leaf=400,
            l2_regularization=10, early_stopping=True, random_state=0)
        model.fit(np.r_[x[~test].reshape(-1, flat), extra_x.reshape(-1, flat)],
                  np.r_[y[~test].ravel(), extra_y.ravel()])
        truth = y[test].ravel()
        auc = roc_auc_score(truth, model.predict_proba(x[test].reshape(-1, flat))[:, 1])
        error = np.sqrt((1 / truth.sum() + 1 / (1 - truth).sum()) / 12)
        print(f"{'planted pattern' if planted else 'real draws':<16} AUC {auc:.4f} +/- {error:.4f}")


if __name__ == '__main__':
    main()
