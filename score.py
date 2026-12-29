"""Score a fixed label bank and same-seed changes. No generative captioning."""

import sys
import os
import json
from pathlib import Path
import numpy as np
from PIL import Image

os.environ.setdefault("HF_HOME", "E:/Antti-HuggingFace")
os.environ["HF_HUB_OFFLINE"] = "1"
sys.path.insert(0, sys.argv[1])
import bridge
import torch

torch.set_num_threads(4)
eye = bridge.load_eye()
labels = "ancient modern night day dark bright old new abandoned futuristic sunny foggy stormy calm snowy warm cold ruined industrial empty natural golden coastal lighthouse castle tower house church boat mountain island ocean forest beach rocks building abstract blurry".split()
txt = eye.text(["a photograph of " + w for w in labels])
files = sorted(Path("shots").glob("*.jpg")) + sorted(Path("frames").glob("*.jpg"))
images = {}
for i in range(0, len(files), 8):
    batch = files[i : i + 8]
    images.update(
        zip(
            [p.as_posix() for p in batch],
            eye.images([Image.open(p).convert("RGB") for p in batch]),
        )
    )
scores = {}
for path, x in images.items():
    base = images[
        path.rsplit("-", 1)[0]
        + "-"
        + ("8" if "knob-" in path else "2" if path.startswith("shots") else "0")
        + ".jpg"
    ]
    scores[path] = dict(
        cos=round(float(x @ base), 6),
        dots=dict(zip(labels, (x @ txt.T).round(7).tolist())),
    )
Path("scores.json").write_text(json.dumps(scores, indent=1))
print(len(scores), "images")

edge = {}
for seed in [11, 37]:
    for i in range(9):
        x = np.stack(
            [
                images[f"shots/{w}-{seed}-{i}.jpg"]
                for w in Path("painted.txt").read_text().split()[:6]
            ]
        )
        edge[f"{seed}-{i}"] = float((x @ x.T)[np.triu_indices(6, 1)].mean())
Path("edges.json").write_text(json.dumps(edge, indent=2))
