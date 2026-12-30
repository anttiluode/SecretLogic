"""Visualize decoded words, with no visual feedback into the text ranking."""

from pathlib import Path
import json
import sys
import os

os.environ.setdefault("HF_HOME", "E:/Antti-HuggingFace")
os.environ["HF_HUB_OFFLINE"] = "1"
from op_data import test, both

sys.path.insert(0, sys.argv[1])
from paint2 import Synth

subjects = {
    "empty": "glass",
    "dirty": "car",
    "open": "door",
    "happy": "man",
    "tall": "building",
    "rough": "stone",
}
data = {
    **json.load(open("op_static.json"))["data"],
    **json.load(open("op_context.json"))["data"],
}


def hits(method):
    return sum(data[method][x]["rank"] == 1 for x, _ in both(test))


best = max(["mean", "nearestOffset", "residual"], key=hits)
Path("op_frames").mkdir(exist_ok=True)
sy = Synth()
records = []
for w, noun in subjects.items():
    record = {"x": w, "noun": noun}
    for k, t in [
        ("source", w),
        ("arithmetic", data[best][w]["top"][0]),
        ("signal", data["signal"][w]["top"][0]),
        ("reference", dict(both(test))[w]),
    ]:
        path = Path(f"op_frames/{w}-{t}.jpg")
        prompt = f"a photograph of {'an' if t[0] in 'aeiou' else 'a'} {t} {noun}"
        if not path.exists():
            print(path, flush=True)
            pic = sy.paint(
                prompt,
                7,
                "all slots",
                [0, 1, 2],
                11,
                512,
                4,
                False,
                "prompt",
                None,
                False,
            )[1]
            pic.save(path, quality=94)
        record[k] = [t, path.as_posix()]
    records.append(record)
Path("op_gallery.json").write_text(json.dumps(dict(best=best, rows=records), indent=2))
