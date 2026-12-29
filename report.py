"""Verify every expected image and publish paired scores as a readable table."""

from pathlib import Path
import json
from PIL import Image
import numpy as np
from itertools import combinations

S = json.loads(Path("scores.json").read_text())
E = json.loads(Path("edges.json").read_text())
levels = [-2, -1, -0.6, -0.35, -0.1, 0, 0.5, 1, 2]
ids = [7, 0, 6, 1, 5, 2, 3, 4, 8]
knob = [-2, -1, -0.6, -0.5, -0.4, -0.3, -0.2, -0.1, 0, 0.5, 1, 2]
seeds = [11, 37]


def margin(path, a="ancient", b="modern"):
    d = S[path]["dots"]
    return d[b] - d[a]


def shot(w, s, i):
    return f"shots/{w}-{s}-{i}.jpg"


def check():
    expected = set()
    for s in seeds:
        for w in Path("painted.txt").read_text().split() + ["orbit", "knob"]:
            expected.update(shot(w, s, i) for i in range(12 if w == "knob" else 9))
        expected.update(
            f"frames/{scene}-{s}-{i}.jpg"
            for scene in ["lighthouse", "house", "bridge"]
            for i in range(6)
        )
        for w in ["modern", "night", "day", "dark", "bright", "orbit"]:
            assert (
                Path(shot(w, s, 2)).read_bytes()
                == Path(shot("ancient", s, 2)).read_bytes()
            )
    assert set(S) == expected and len(S) == 222
    for p, d in S.items():
        with Image.open(p) as im:
            assert im.size == (512, 512)
            im.verify()
        assert len(d["dots"]) == 38 and all(abs(x) <= 1 for x in d["dots"].values())
    assert len(E) == 18


check()
out = [
    "# Paired measurements",
    "",
    "All entries below are cosine differences multiplied by 1,000 for readability, except the final similarity table. Each image is paired with its own seed. Two seeds give an exploratory check only.",
    "",
]


def table(title, labels, rows):
    out.extend(
        [
            "## " + title,
            "",
            "| " + " | ".join(labels) + " |",
            "|" + "---:|" * len(labels),
        ]
    )
    for name, *data in rows:
        out.append(
            "| "
            + str(name)
            + " | "
            + " | ".join(f"{v * 1000:+.2f}" for v in data)
            + " |"
        )
    out.append("")


table(
    "Original knob, modern minus ancient",
    ["Strength", "11", "37"],
    [(v, *[margin(shot("knob", s, i)) for s in seeds]) for i, v in enumerate(knob)],
)
table(
    "Slot trajectories, modern minus ancient",
    ["Travel", "Line 11", "Arc 11", "Line 37", "Arc 37"],
    [
        (v, *[margin(shot(w, s, i)) for s in seeds for w in ["ancient", "orbit"]])
        for v, i in zip(levels, ids)
    ],
)
table(
    "Free prompts, modern minus ancient",
    [
        "Scene",
        "Plain",
        "Ancient",
        "Ancient minus ancient",
        "Plain minus ancient",
        "Plain plus modern",
        "Modern",
    ],
    [
        (f"{w} {s}", *[margin(f"frames/{w}-{s}-{i}.jpg") for i in range(6)])
        for w in ["lighthouse", "bridge", "house"]
        for s in seeds
    ],
)
table(
    "Change in partner minus source from neutral",
    ["Source → partner (seed)", "−2", "−1", "−0.6", "−0.35", "−0.1", "+1"],
    [
        (
            w + " → " + v + " (" + str(s) + ")",
            *[
                margin(shot(w, s, i), w, v) - margin(shot(w, s, 2), w, v)
                for i in ids[:5] + [4]
            ],
        )
        for w, v in [
            ("ancient", "modern"),
            ("modern", "ancient"),
            ("day", "night"),
            ("night", "day"),
            ("dark", "bright"),
            ("bright", "dark"),
        ]
        for s in seeds
    ],
)
out.extend(
    [
        "## Mean cross-word image similarity",
        "",
        "Mean of 15 pairwise SigLIP cosines across six modifiers. All six zero inputs match by construction.",
        "",
        "| Travel | 11 | 37 |",
        "|---:|---:|---:|",
    ]
)
for v, i in zip(levels, ids):
    out.append(
        "| "
        + str(v)
        + " | "
        + " | ".join(f"{E[str(s) + '-' + str(i)]:.4f}" for s in seeds)
        + " |"
    )
Path("RESULTS.md").write_text("\n".join(out) + "\n", encoding="utf8")
print("Verified", len(S), "frames")
# Cross-check convergence using pixel intensities, independently of SigLIP.


def rgb(p):
    with Image.open(p) as im:
        return np.asarray(im.convert("RGB"), dtype=np.float32)


def rms(x, y):
    return float(np.mean((x - y) ** 2) ** 0.5)


def cross(seed, i):
    group = [rgb(shot(w, seed, i)) for w in Path("painted.txt").read_text().split()[:6]]
    return float(np.mean([rms(x, y) for x, y in combinations(group, 2)]))


pixels = {f"{s}-{i}": round(cross(s, i), 3) for s in seeds for i in ids}
Path("pixels.json").write_text(json.dumps(pixels, indent=2))
T = [
    "",
    "## Mean pairwise RGB distance",
    "",
    "Same 15 comparisons per seed as above. Each distance is the root mean square difference of 8-bit RGB levels on the saved JPEGs. Smaller means more alike.",
    "",
    "| Travel | 11 | 37 |",
    "|---:|---:|---:|",
]
for v, i in zip(levels, ids):
    T.append(
        "| "
        + str(v)
        + " | "
        + " | ".join(str(pixels[f"{s}-{i}"]) for s in seeds)
        + " |"
    )
with Path("RESULTS.md").open("a", encoding="utf8") as f:
    f.write("\n".join(T) + "\n")
