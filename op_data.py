import json
import re
import numpy as np
from pathlib import Path
from tokenizers import Tokenizer


def vocabulary(root):
    tok = Tokenizer.from_file(str(Path(root) / "tokenizer/tokenizer.json"))
    rows = sorted(
        (i, w[1:])
        for w, i in tok.get_vocab().items()
        if re.fullmatch("Ġ[a-z]{3,12}", w)
    )
    ids, words = zip(*rows)
    assert len(words) == 23789
    return tok, ids, words


groups = {}
for line in Path("opposites.tsv").read_text().splitlines():
    if line.startswith("#"):
        group = line[1:]
        groups[group] = []
    elif line.strip():
        groups[group].append(line.split())
train = groups["train"]
dev = groups["validation"]
test = sum(list(groups.values())[2:], [])


def both(pairs):
    return [(x, y) for a, b in pairs for x, y in [(a, b), (b, a)]]


pairs = both(dev) + both(test)
sources = [x for x, y in pairs]
assert len(set(sources + [x for x, y in both(train)])) == len(sources) + 2 * len(train)
gains = [-1, -0.5, 0, 0.25, 0.5, 1, 2]


def assess(scores, queries, words, raw=None):
    idx = {w: i for i, w in enumerate(words)}
    out = {}
    for i, ((x, y), s) in enumerate(zip(queries, scores)):
        s = s.copy()
        s[idx[x]] = -np.inf
        rank = int((s > s[idx[y]]).sum()) + 1
        order = np.argsort(-s, kind="stable")
        if np.count_nonzero(s == s[idx[y]]) > 1:
            rank = int(np.where(order == idx[y])[0][0]) + 1
        out[x] = {"rank": rank, "top": [words[k] for k in order[:5]]}
        if raw is not None:
            out[x]["raw"] = raw[i]
    return out


def mrr(out):
    return float(np.mean([1 / r["rank"] for r in out.values()]))


def save(name, d):
    Path(name + ".json").write_text(json.dumps(d, indent=1))
