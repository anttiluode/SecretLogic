import sys
import os
from pathlib import Path

os.environ.setdefault("HF_HOME", "E:/Antti-HuggingFace")
os.environ["HF_HUB_OFFLINE"] = "1"
sys.path.insert(0, sys.argv[1])
from paint2 import Synth

Path("frames").mkdir(exist_ok=True)
s = Synth()
for seed in [11, 37]:
    for scene in [
        "lighthouse beside the sea",
        "bridge over a river",
        "house in a forest",
    ]:
        for i, (adj, w, k) in enumerate(
            [
                ("", "", 0),
                ("ancient ", "", 0),
                ("ancient ", "ancient", -1),
                ("", "ancient", -1),
                ("", "modern", 1),
                ("modern ", "", 0),
            ]
        ):
            path = Path(f"frames/{scene.split()[0]}-{seed}-{i}.jpg")
            if path.exists():
                continue
            print(path, flush=True)
            img = s.paint(
                ("an " if adj.startswith("a") else "a ") + adj + scene,
                7,
                "all slots",
                [0, 1, 2],
                seed,
                512,
                4,
                False,
                "prompt",
                None,
                False,
                w,
                k,
            )[1]
            img.save(path, quality=94)
