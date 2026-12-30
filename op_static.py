from bank import V, unit, words
from op_data import both, train, dev, pairs, gains, assess, mrr, save
import numpy as np


def rows(q):
    return np.stack([V[words.index(a)] for a, b in q])


x = rows(pairs)
a = rows(train)
b = rows([(v, u) for u, v in train])
Q = np.linalg.qr((b - a).T)[0]
end = rows(both(train))
j = np.argmax(x @ end.T, axis=1)
closest = end[j ^ 1] - end[j]
reflection = x - 2 * (x @ Q) @ Q.T
assert np.max(abs(np.linalg.norm(reflection, axis=1) - 1)) < 1e-5
data = {}
grid = {}
for name, v in [("neighbor", x), ("negate", -x), ("mirror", reflection)]:
    data[name] = assess(v @ V.T, pairs, words)
n = len(both(dev))
for name, d in [("mean", (b - a).mean(0)), ("nearestOffset", closest)]:
    tests = [
        (g, mrr(assess(unit((x + g * d)[:n]) @ V.T, pairs[:n], words))) for g in gains
    ]
    grid[name] = sorted(tests, key=lambda r: -r[1])
    g = grid[name][0][0]
    data[name] = assess(unit(x + g * d) @ V.T, pairs, words)
save("op_static", dict(grid=grid, data=data))
print(grid)
