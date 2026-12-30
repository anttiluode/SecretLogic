"""Reproduce the measurements and assemble a self-contained offline lab."""

import json
import base64
import numpy as np
from pathlib import Path


def read(n):
    return json.loads(Path(n + ".json").read_text())


E = read("eq_data")
C = read("composition")
F = read("compose_followup")
rows = [
    "# The token EQ and the task chain",
    "",
    "Open [the viewer](signal.html). The EQ uses Qwen3-1.7B. The operation panel uses Qwen3-4B, the text encoder shipped with FLUX.2 klein. They are separate tests.",
    "",
    "## Where the analogy works",
    "",
    "In SighImageX an image determines its own spectral gains. A head also chooses a matrix from its input. With attention weights frozen, each scalar value channel is mixed as y = A x. A fixed circular convolution is diagonal in the Fourier basis. For general attention, F A F* has off-diagonal entries. Those entries carry an input tone into other frequencies. A large output can therefore mean that the signal was redirected, even to a constant.",
    "",
    "Query and key projections mix features within each token. Rotary position embeddings rotate feature pairs at different rates as positions change. They help determine attention scores. They are not an FFT of the prompt. The feed-forward block processes each position separately with learned nonlinearities. The head output projections and residual paths can add and subtract signals. None of those operations is part of the frozen mixing measurement. See [the Transformer](https://arxiv.org/abs/1706.03762) and [RoFormer](https://arxiv.org/abs/2104.09864).",
    "",
    "## High-frequency response",
    "",
    "Each cell is total RMS gain / matching-bin amplitude for 16, 32 and 64 cycles per 128 tokens. Average over those three bins and every head in the group.",
    "",
    "| Input | Blocks 0–8 | 9–18 | 19–27 |",
    "|---|---:|---:|---:|",
]
for name, d in E["data"].items():
    z = np.array(d["curves"])
    assert z.shape == (28, 16, 10, 3) and np.isfinite(z).all()
    assert len(base64.b64decode(d["waves"])) == 28 * 16 * 10 * 128
    assert np.allclose(z[..., 0] ** 2, z[..., 1] ** 2 + z[..., 2], atol=0.00003)
    row = [s[..., 7:, :2].mean((0, 1, 2)) for s in (z[:9], z[9:19], z[19:])]
    rows.append("|" + name + "|" + "|".join(f"{a:.3f} / {b:.3f}" for a, b in row) + "|")
rows += [
    "",
    "The early vs late total-gain conjecture holds for the story and its shuffled version but reverses with one repeated token. Matching-bin amplitude falls in all three. No semantic gist or coarse-to-fine perceptual hierarchy was measured.",
    "",
    "The most striking story example is L19H4. Its mean attention to the first token is 94.4%. For alternating +1 and −1, total gain is 0.953, same-bin amplitude 0.015 and DC amplitude 0.940. At the same frequency L0H3 stays near a direct path (0.945 matching), while L4H1 smooths (0.033 matching). These illustrative heads were picked after inspecting the results.",
    "",
    "The ten complex test tones have unit amplitude. Total gain is the square root of mean squared magnitude. Matching-bin amplitude is the absolute mean of output times conjugate input. DC is absolute mean output. The scope displays the real component quantized to signed 8-bit values. The code checks ideal circular delay and two-tap controls. Boundaries alone can cause frequency spreading. The story is short and repeated to fill the window. Measurements concern value mixing, not end-to-end sensitivity.",
    "",
    "## Composition",
    "",
    "First use block 19 and gain 1.5 for each of six tasks without adaptation. Then separately try development-selected blocks and gains for plural, past, general and French. The follow-up was added after the original settings failed on several tasks. It is exploratory. The live baseline supplies eight examples at each step. Each call chooses the first eligible token from the same 23,789 entries, including the input. Raw alternatives are stored for the original run.",
    "",
    "Strict requires both intermediate and final answers. The reverse route uses its own intermediate key. Final counts ignore how the model got there. Each row has 12 cases.",
    "",
    "| Settings | Tasks | First | Strict | Reverse strict | Final |",
    "|---|---|---:|---:|---:|---:|",
]
for mode in ["fixed", "tuned", "live"]:
    for n, g in C["tasks"].items():

        def get(i, k):
            return g[i][k]["first"] if mode == "fixed" else F["data"][mode][n][i][k]

        def hits(k, t):
            return np.array([get(i, k) == r[t] for i, r in enumerate(g)])

        first = hits("first", "a")
        final = hits("chain", "y")
        rev = hits("reverseFirst", "b") & hits("reverse", "y")
        rows.append(
            f"|{mode}|{n}|{first.sum()}|{(first & final).sum()}|{rev.sum()}|{final.sum()}|"
        )
rows += [
    "",
    "One-call controls use the fixed settings. The input is eligible, so copying can score as a round trip.",
    "",
    "| Tasks | Bare final | Sum final | Half-sum final |",
    "|---|---:|---:|---:|",
]
for n, g in C["tasks"].items():
    rows.append(
        "|"
        + n
        + "|"
        + "|".join(
            str(sum(r[k]["first"] == r["y"] for r in g))
            for k in ["bare", "sum", "half"]
        )
        + "|"
    )
rows += [
    "",
    "The second step consumes a decoded word, not a direct hidden-state chain. Summing vectors is commutative by construction. The panel includes ambiguous and associated pairs, and some vocabulary overlaps with the demonstration lists. Categories and translation are especially sensitive to single-token restrictions. Results are descriptive, not a test of a universal algebra.",
    "",
    "## Reproduce",
    "",
    "Run eq_probe.py with the local Qwen3-1.7B snapshot path, compose.py and compose_followup.py each with the FLUX snapshot path, then signal_report.py. The model scripts expect CUDA and the local environment described in README. The report rebuilds the viewer and the portable TokenEQ.html one directory up.",
]
F["once"] = read("compose_once")
rows += [
    "",
    "## Exploratory one-pass follow-up",
    "",
    "After calibration, inject both signals in one call at the individually selected blocks and gains. When the blocks coincide, add the two interventions in the same block. No intermediate word is decoded. Compare to the separate two-call runs above. Reproduce with compose_once.py after compose_followup.py and before running this report.",
    "",
    "| Task | Final key / 12 | Raw exact / 12 |",
    "|---|---:|---:|",
]
for n, g in C["tasks"].items():
    predictions = F["once"][n]
    hits = sum(p["first"] == r["y"] for r, p in zip(g, predictions))
    raw = sum(p["raw"] == " " + r["y"] for r, p in zip(g, predictions))
    rows.append(f"|{n}|{hits}|{raw}|")
Path("SIGNALS.md").write_text("\n".join(rows) + "\n", encoding="utf8")
data = (
    "const E="
    + json.dumps(E, separators=(",", ":"))
    + ",C="
    + json.dumps(C)
    + ",F="
    + json.dumps(F)
    + ";"
)
Path("signal_data.js").write_text(data)
doc = Path("signal.html").read_text(encoding="utf8")
for n in ["signal_data", "signal"]:
    doc = doc.replace(
        f'<script src="{n}.js"></script>',
        "<script>" + Path(n + ".js").read_text(encoding="utf8") + "</script>",
    )
Path("../TokenEQ.html").write_text(doc, encoding="utf8")
