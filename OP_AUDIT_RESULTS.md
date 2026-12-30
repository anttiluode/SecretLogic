# OP_AUDIT follow-up: results (run by Claude after Astra's session ended)

`op_audit.py`, Qwen3-4B text encoder of FLUX.2 klein, block 19, gain 1.5 (the selected shared-signal setting),
138 held-out directed questions. Every vector is extracted as in op_model.py. Raw log: op_audit.log; data: op_audit.json.
The sense probe in OP_AUDIT.md was not run.

| Prefix the vector is extracted from | First | Top 5 | MRR |
|---|---:|---:|---:|
| true training pairs (the shared signal) | 110 | 133 | 0.866 |
| answers shifted by 1 (the original shuffled control) | 101 | 122 | 0.805 |
| shift 2 / 3 / 4 / 5 / 6 | 80 / 78 / 56 / 78 / 78 | | 0.53-0.67 |
| answers shifted by 7 | **110** | 128 | 0.861 |
| mean of the seven mismatched vectors | 84 | 117 | 0.708 |
| unrelated noun pairs (apple -> river ...) | 84 | 114 | 0.702 |
| copy (x -> x) | 37 | 72 | 0.389 |
| true minus mean mismatched | 94 | 121 | 0.763 |
| same, rescaled to the true vector's norm (x2.78) | 103 | | 0.828 |

Reference rows from OPPOSITE_RESULTS.md: bare arrow 65, best arithmetic (residual offset) 74.

## Reading

- Any "x -> y" pair format lifts retrieval from 65 (bare) to about 84, even with unrelated nouns. Most of the
  shared signal's margin over arithmetic is the format.
- The true pairing ties with one mismatched pairing (shift 7: 110) and is close to another (shift 1: 101). The
  spread across mismatches is large (56-110). Shift 7's answers are still all words from opposite pairs (black,
  new, day, bright, cold, wet, late, elderly), so "answers that are opposite-pole words" may be what matters, not
  each source meeting its own partner.
- The difference vector (true minus mean mismatched) on its own gets 94-103, above bare and above the format
  controls. So there is something beyond format, but with one true list and seven mismatched ones, the true list
  cannot be shown to be special (it ranks tied first of 8).
- Net: an example-derived operation beats plain vector arithmetic, as the original test found, but this is the
  known function-vector effect (Todd et al. 2023) plus a strong format component. It does not yet show a
  general *opposite* operation as distinct from "give a contrast word".
