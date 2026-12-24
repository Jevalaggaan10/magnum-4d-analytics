"""Train a small transformer to predict the next digit of the draw history.

Trained on both operators before 2019, stopped on 2019-2021, tested on Da Ma
Cai since 2022. It sees the previous 24 numbers. The score is information
gained per digit over guessing (0 = none). The second run plants a pattern (5%
of numbers copy the one before) worth about 0.010. Takes three minutes per run
on an Apple GPU.

    pip install torch
    python -m research.transformer
"""

import time

import numpy as np
import torch
import torch.nn.functional as F
from torch import nn

from fourd.data import load
from fourd.lenses import DIGITS

LENGTH, WIDTH, HEADS, DRAW = 100, 96, 4, 92  # a draw is 23 numbers x 4 digits
SECONDS = 170
DEVICE = 'mps' if torch.backends.mps.is_available() else 'cuda' if torch.cuda.is_available() else 'cpu'
POSITIONS = torch.arange(LENGTH, device=DEVICE)


def digits(operator: str, start: str, end: str, planted: float) -> torch.Tensor:
    history = load(operator)
    keep = (history.codes >= 0).all(axis=1)
    numbers = history.codes[keep].astype(int).ravel()
    for i in np.flatnonzero(np.random.default_rng(5).random(len(numbers)) < planted):
        numbers[i] = numbers[max(i - 1, 0)]
    dates = history.dates[keep]
    draws = numbers.reshape(-1, 23)[(dates >= start) & (dates < end)]
    return torch.tensor(DIGITS[draws].reshape(-1), device=DEVICE)


class Block(nn.Module):
    def __init__(self):
        super().__init__()
        self.norm1, self.norm2 = nn.LayerNorm(WIDTH), nn.LayerNorm(WIDTH)
        self.qkv, self.out = nn.Linear(WIDTH, 3 * WIDTH), nn.Linear(WIDTH, WIDTH)
        self.mlp = nn.Sequential(nn.Linear(WIDTH, 4 * WIDTH), nn.GELU(), nn.Linear(4 * WIDTH, WIDTH))

    def forward(self, x):
        b, t, w = x.shape
        q, k, v = self.qkv(self.norm1(x)).view(b, t, 3, HEADS, w // HEADS).permute(2, 0, 3, 1, 4)
        attended = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + self.out(attended.transpose(1, 2).reshape(b, t, w))
        return x + self.mlp(self.norm2(x))


class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.digit, self.position = nn.Embedding(10, WIDTH), nn.Embedding(LENGTH, WIDTH)
        self.blocks, self.head = nn.Sequential(Block(), Block()), nn.Linear(WIDTH, 10)
        nn.init.zeros_(self.head.weight)
        nn.init.zeros_(self.head.bias)

    def forward(self, x):
        return self.head(self.blocks(self.digit(x) + self.position.weight))


@torch.no_grad()
def gain(model: Model, stream: torch.Tensor) -> np.ndarray:
    """Average information gained per digit, one value per draw."""
    losses = []
    for starts in torch.arange(0, len(stream) - LENGTH - 1, DRAW, device=DEVICE).split(256):
        i = starts[:, None] + POSITIONS
        loss = F.cross_entropy(model(stream[i]).transpose(1, 2), stream[i + 1], reduction='none')
        losses.append(loss[:, -DRAW:].mean(1))
    return np.log(10) - torch.cat(losses).cpu().numpy()


def run(planted: float) -> np.ndarray:
    torch.manual_seed(0)
    train = torch.cat([digits(op, '1990', '2019', planted) for op in ('damacai', 'magnum')])
    stop, test = digits('damacai', '2019', '2022', planted), digits('damacai', '2022', '2100', planted)
    model = Model().to(DEVICE)
    optimizer = torch.optim.AdamW(model.parameters(), 1e-3, weight_decay=0.05)
    best, weights, step, began = -np.inf, None, 0, time.time()
    while time.time() - began < SECONDS or weights is None:
        i = (torch.randint((len(train) - LENGTH - 1) // 4, (128,), device=DEVICE) * 4)[:, None] + POSITIONS
        loss = F.cross_entropy(model(train[i]).transpose(1, 2), train[i + 1])
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        step += 1
        if step % 200 == 0 and (score := gain(model, stop).mean()) > best:
            best, weights = score, {k: v.clone() for k, v in model.state_dict().items()}
    model.load_state_dict(weights)
    return gain(model, test)


if __name__ == '__main__':
    for name, planted in (('real draws', 0.0), ('planted pattern', 0.05)):
        g = run(planted)
        print(f'{name:<16} {g.mean():+.5f} +/- {g.std() / len(g) ** 0.5:.5f}')
