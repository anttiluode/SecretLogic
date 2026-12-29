"""Paired image readout for the frozen turn panel."""

from pathlib import Path
import sys
import os
import json

os.environ.setdefault("HF_HOME", "E:/Antti-HuggingFace")
os.environ["HF_HUB_OFFLINE"] = "1"
sys.path.insert(0, sys.argv[1])
from PIL import Image
import torch
import bridge

torch.set_num_threads(4)
eye = bridge.load_eye()
labels = ["modern", "ancient", "lighthouse", "bridge", "house"]
texts = eye.text(["a photograph of " + w for w in labels])
matched = "--matched" in sys.argv
files = sorted(Path("matched" if matched else "turns").glob("*.jpg"))
assert len(files) == (18 if matched else 54)
rows = {}
for i in range(0, len(files), 6):
    batch = files[i : i + 6]
    ims = eye.images([Image.open(p).convert("RGB") for p in batch])
    for p, scores in zip(batch, ims @ texts.T):
        rows[p.stem] = dict(zip(labels, map(float, scores)))
    print(i + 6, flush=True)
Path("matched_scores.json" if matched else "turn_scores.json").write_text(
    json.dumps(rows, indent=2)
)
