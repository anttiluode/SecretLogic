import os
import sys
from pathlib import Path

os.environ.setdefault("HF_HOME", "E:/Antti-HuggingFace")
os.environ["HF_HUB_OFFLINE"] = "1"
sys.path.insert(0, sys.argv[1])
from paint2 import Synth


import torch


class Mirror(Synth):
    def extrapolate(self, a, b, t):
        x = self.concept(a, None, None, None)
        y = self.concept(b, None, None, None)
        if b == "ancient" and getattr(self, "rotate", False):
            u = x / x.norm()
            v = y - u * (u @ y)
            theta = torch.atan2(v.norm(), u @ y)
            return x.norm() * (
                torch.cos(t * theta) * u + torch.sin(t * theta) * v / v.norm()
            )
        return (1 - t) * x + t * y

    def slot_writes(self, slots, block, vec, vkey):
        if vec is not None:
            return super().slot_writes(slots, block, vec, vkey)
        return [
            (p, self.extrapolate(a, b, t)) for p, (a, b, t) in zip(self.slot_pos, slots)
        ]


def render():
    Path("shots").mkdir(exist_ok=True)
    s = Mirror()
    # Original UI defaults, all four slot words fixed. Only the word knob changes.
    for seed in [11, 37]:
        for i, k in enumerate(
            [-2, -1, -0.6, -0.5, -0.4, -0.3, -0.2, -0.1, 0, 0.5, 1, 2]
        ):
            path = Path(f"shots/knob-{seed}-{i}.jpg")
            if path.exists():
                continue
            args = (
                ["ancient", k]
                + ["", 0] * 5
                + [
                    v
                    for word in ["golden", "ancient", "coastal", "lighthouse"]
                    for v in (word, word, 0)
                ]
            )
            img = Synth.paint(
                s,
                "",
                7,
                "all slots",
                [0, 1, 2],
                seed,
                512,
                4,
                False,
                "slots",
                None,
                False,
                *args,
            )[1]
            img.save(path, quality=94)
            print(path, flush=True)

    for seed in [11, 37]:
        for name in Path("painted.txt").read_text().split() + ["orbit"]:
            s.rotate = name == "orbit"
            w = "ancient" if s.rotate else name
            noun = w in ["lighthouse", "castle"]
            for i, t in [
                (2, 0),
                (0, -1),
                (4, 1),
                (1, -0.35),
                (3, 0.5),
                (5, -0.1),
                (6, -0.6),
                (7, -2),
                (8, 2),
            ]:
                path = Path(f"shots/{name}-{seed}-{i}.jpg")
                if path.exists():
                    continue
                ctx = [
                    "golden",
                    "quiet" if noun else "thing",
                    "coastal",
                    "thing" if noun else "lighthouse",
                ]
                slots = [(a, a, 0.0) for a in ctx]
                slots[3 if noun else 1] = ("thing", w, t)
                previous = Path(
                    f"shots/{'lighthouse' if noun else 'ancient'}-{seed}-2.jpg"
                )
                if not t and previous.exists():
                    path.write_bytes(previous.read_bytes())
                    continue
                args = ["", 0] * 6 + [v for slot in slots for v in slot]
                s.clean.clear()
                image = s.paint(
                    "",
                    7,
                    "all slots",
                    [0, 1, 2],
                    seed,
                    512,
                    4,
                    False,
                    "slots",
                    None,
                    False,
                    *args,
                )[1]
                image.save(path, quality=94)
                print(path, flush=True)


if __name__ == "__main__":
    render()
