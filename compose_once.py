"""One-pass follow-up. Freeze individual calibration and apply both once, together."""

import json
from pathlib import Path
import op_model as M
from compose_set import cases, donors
from op_data import save

settings = json.loads(Path("compose_followup.json").read_text())["chosen"]
settings["Opposite"] = [19, 1.5]
signals = {}
for name, (k, g) in settings.items():
    M.extra[name] = "\n".join(" " + x + " -> " + y for x, y in donors[name])
    signals[name] = (k, g * (M.capture(name)[k] - M.base[k]))
out = {}
for n, rows in cases.items():
    additions = {}
    for task in n.split(" + "):
        k, v = signals[task]
        additions[k] = additions.get(k, 0) + v

    def inject(change):
        def patch(mod, args, o):
            h = (o[0] if isinstance(o, tuple) else o).clone()
            h[:, -2:] = (h[:, -2:].float() + change).to(h.dtype)
            return (h,) + o[1:] if isinstance(o, tuple) else h

        return patch

    handles = [
        M.layers[k].register_forward_hook(inject(v)) for k, v in additions.items()
    ]
    try:
        s = M.forward(M.prompts([r[0] for r in rows], "bare"))
        out[n] = [
            dict(
                first=M.words[(-v).argsort(kind="stable")[0]],
                raw=M.tok.decode([int(ix)], skip_special_tokens=False),
            )
            for v, ix in zip(s[:, M.bank].cpu().numpy(), s.argmax(-1).tolist())
        ]
        print(n, sum(p["first"] == r[-1] for p, r in zip(out[n], rows)), flush=True)
    finally:
        for h in handles:
            h.remove()
save("compose_once", out)
