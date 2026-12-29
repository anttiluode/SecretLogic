import os
import sys
import json
from pathlib import Path

os.environ.setdefault("HF_HOME", "E:/Antti-HuggingFace")
os.environ["HF_HUB_OFFLINE"] = "1"
sys.path.insert(0, sys.argv[1])
import torch
from paint2 import Synth


class Turn(Synth):
    def slot_writes(self, slots, block, vec, vkey):
        assert vec is None
        return [(p, self.states[a]) for p, (a, _, _) in zip(self.slot_pos, slots)]


def unit(x):
    return x / x.norm()


def angle(x, y):
    return float(torch.rad2deg(torch.acos((unit(x) @ unit(y)).clamp(-1, 1))))


@torch.no_grad()
def main():
    s = Turn()
    s.states = {
        w: s.concept(w, None, None, None)
        for w in "thing golden ancient coastal lighthouse house bridge modern old new cold warm dark bright".split()
    }
    origin = s.states["thing"]

    def offset(w):
        return s.states[w] - origin

    x = offset("ancient")
    meta = {}
    for a, b in [("old", "new"), ("new", "old"), ("cold", "warm"), ("dark", "bright")]:
        u, z = unit(offset(a)), unit(offset(b))
        c = u @ z
        v = unit(z - c * u)
        sn = v @ z

        def rot(t):
            p, q = t @ u, t @ v
            return t + ((c - 1) * p - sn * q) * u + (sn * p + (c - 1) * q) * v

        y = rot(x)
        assert (rot(u) - z).norm() < 1e-4 and abs(y.norm() / x.norm() - 1) < 1e-5
        key = a + "-" + b
        s.states[key] = y + origin
        meta[key] = dict(
            turn=angle(u, z),
            movement=angle(x, y),
            modern_angle=angle(y, offset("modern")),
        )
    meta["base_angle"] = angle(x, offset("modern"))
    modes = ["ancient", "old-new", "new-old", "cold-warm", "dark-bright", "modern"]
    folder = "turns"
    if "--matched" in sys.argv:
        folder = "matched"
        anchor = unit(x)
        forward = unit(s.states["old-new"] - origin)
        co = anchor @ forward
        modes = ["offset", "endpoint"]
        meta = {}
        for mode, d in zip(modes, [offset("new") - offset("old"), offset("new")]):
            tangent = unit(d - anchor * (d @ anchor))
            y = x.norm() * (co * anchor + torch.sqrt(1 - co**2) * tangent)
            assert (
                abs(angle(x, y) - angle(x, forward)) < 0.001
                and abs(y.norm() / x.norm() - 1) < 1e-5
            )
            s.states[mode] = origin + y
            meta[mode] = dict(
                movement=angle(x, y), modern_angle=angle(y, offset("modern"))
            )
    Path(folder).mkdir(exist_ok=True)
    Path("angles.json" if folder == "turns" else "matched_angles.json").write_text(
        json.dumps(meta, indent=2)
    )
    print(meta, flush=True)
    for seed in [11, 37, 83]:
        for obj in ["lighthouse", "bridge", "house"]:
            for mode in modes:
                p = Path(folder, f"{obj}_{seed}_{mode}.jpg")
                if p.exists():
                    continue
                args = ["", 0] * 6 + [
                    v for w in ["golden", mode, "coastal", obj] for v in (w, w, 0)
                ]
                im = s.paint(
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
                im.save(p, quality=94)
                print(p, flush=True)


if __name__ == "__main__":
    main()
