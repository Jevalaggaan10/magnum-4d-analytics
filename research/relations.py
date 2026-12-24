"""Search for any linear rule linking one winning number to another.

A rule such as "last digit = 3 x previous last digit + first digit" (mod 10)
shows up as a peak in the Fourier transform of the 10^8 possible number pairs.
One transform checks all 10^8 rules at once. The last line plants a rule in 5%
of the numbers to show that the search can find one. Needs about 1 GB of memory.

    python -m research.relations [damacai|magnum]
"""

import sys

import numpy as np
from scipy.fft import rfftn

from fourd.data import load


def strongest(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    """Highest peak and the probability that chance alone gives one as high."""
    table = np.bincount(a * 10_000 + b, minlength=10 ** 8).astype(np.float32).reshape((10,) * 8)
    spectrum = rfftn(table, workers=2, overwrite_x=True)
    power = (spectrum.real ** 2 + spectrum.imag ** 2) / len(a)
    power.flat[0] = 0
    peak = float(power.max())
    return peak, float(-np.expm1(-5e7 * np.exp(-peak)))


def main() -> None:
    history = load(sys.argv[1] if len(sys.argv) > 1 else 'damacai')
    codes = history.codes[(history.codes >= 0).all(axis=1)].astype(int)

    planted = codes.copy()
    chosen = np.random.default_rng(0).random(codes[1:].shape) < 0.05
    planted[1:][chosen] = (codes[:-1][chosen] * 7 + 13) % 10_000

    for name, a, b in [('same slot, previous draw', codes[:-1], codes[1:]),
                       ('next slot, same draw', codes[:, :-1], codes[:, 1:]),
                       ('planted 5% rule', planted[:-1], planted[1:])]:
        peak, p = strongest(a.ravel(), b.ravel())
        print(f'{name:<26} peak {peak:6.1f} (chance is about 18)   p = {p:.2f}')


if __name__ == '__main__':
    main()
