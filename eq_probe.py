"""Attention as a conditional, time-varying mixing matrix. No value or output weights."""

from pathlib import Path
import sys
import json
import base64
import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

path = sys.argv[1]
tok = AutoTokenizer.from_pretrained(path, local_files_only=True)
m = AutoModelForCausalLM.from_pretrained(
    path,
    local_files_only=True,
    dtype=torch.float32,
    device_map={"": 0},
    attn_implementation="eager",
    use_kernels=False,
).eval()
N = 128
text = "A lighthouse stood on the island. Every morning the keeper cleaned the glass and watched the boats come home. One evening the fog came down, and a red boat vanished behind the rocks. The keeper lit the lamp and waited. At midnight a bell rang across the water. A child waved from the deck. "
story = tok.encode(text * 5, add_special_tokens=False)[:N]
shuffle = np.random.default_rng(42).permutation(story).tolist()
repeat = tok.encode(" light", add_special_tokens=False) * N
inputs = {"story": story, "shuffled": shuffle, "repeated": repeat}
bins = [1, 2, 3, 4, 6, 8, 12, 16, 32, 64]
W = np.exp(2j * np.pi * np.arange(N)[:, None] * np.array(bins) / N).astype("complex64")


def measure(A):
    Y = A @ W
    c = (W.conj() * Y).mean(axis=-2)
    power = np.mean(np.abs(Y) ** 2, axis=-2)
    gain = np.sqrt(power)
    off = np.maximum(0, power - abs(c) ** 2)
    return np.stack([gain, abs(c), off], -1).round(5)


identity = np.eye(N, dtype=np.float32)
delay = np.roll(identity, -1, axis=1)
assert np.allclose(measure(delay)[:, 0], 1) and np.allclose(
    measure((identity + delay) / 2)[:, 0],
    np.cos(np.pi * np.array(bins) / N),
    atol=0.00001,
)
out = dict(
    bins=bins,
    inputs=inputs,
    story=text,
    controls={
        "delay": measure(delay).tolist(),
        "average": measure((identity + delay) / 2).tolist(),
    },
    data={},
)
with torch.no_grad():
    for name, ids in inputs.items():
        assert len(ids) == N
        r = m(
            input_ids=torch.tensor([ids], device="cuda"),
            use_cache=False,
            output_attentions=True,
            logits_to_keep=1,
        )
        A = torch.stack(r.attentions)[:, 0].cpu().numpy()
        assert A.shape == (28, 16, N, N) and np.allclose(A.sum(-1), 1, atol=0.00001)
        Z = measure(A)
        assert np.isfinite(Z).all() and Z[..., 0].max() < 1.001
        out["data"][name] = dict(
            curves=Z.tolist(),
            self=A.diagonal(axis1=-2, axis2=-1).mean(-1).tolist(),
            previous=A.diagonal(offset=-1, axis1=-2, axis2=-1).mean(-1).tolist(),
        )
        Y = A @ W
        waves = np.rint(Y.real.transpose(0, 1, 3, 2) * 127).astype(np.int8)
        out["data"][name].update(
            waves=base64.b64encode(waves.tobytes()).decode(),
            dc=np.abs(Y.mean(axis=2)).round(5).tolist(),
            first=A[:, :, :, 0].mean(-1).tolist(),
        )
        print(
            name,
            [float(s[..., -3:, 0].mean()) for s in [Z[:9], Z[9:19], Z[19:]]],
            Z[0, 3, :, 0],
            flush=True,
        )
p = Path("eq_data.json")
if p.exists():
    old = json.loads(p.read_text())
    for name in inputs:
        assert np.allclose(
            old["data"][name]["curves"], out["data"][name]["curves"], atol=0.00002
        )
p.write_text(json.dumps(out, separators=(",", ":")))
