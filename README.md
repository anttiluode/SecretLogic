# Secret Logic

**What happens just below zero on “ancient”?** A small interactive atlas for exploring the difference between negating a word, removing an attribute and steering toward a related word.

Open [index.html](index.html) locally with the files beside it. The sliders replay saved interventions. No model, network connection or server is needed to explore them. Click a photograph to enlarge it.

| −2 | −0.5 | 0 |
|---|---|---|
| ![Extreme negative](shots/knob-11-0.jpg) | ![Mild negative](shots/knob-11-3.jpg) | ![Unmodified](shots/knob-11-8.jpg) |

The observation came from Antti Luode's golden, ancient, coastal lighthouse in [PaintBySlidingConcepts2](https://github.com/anttiluode/PaintBySlidingConcepts2). The old blend clamps at the endpoints. Its separate word knob accepts negatives. We kept both routes visible, including a new, genuinely unclamped blend.

## Experiment 04 · Is attention an EQ?

[Open the ten-band EQ and composition lab](signal.html) · [Measurements and methods](SIGNALS.md) · [Initial plan](EQ_PLAN.md)

Select any of 448 heads in Qwen3-1.7B. Change the input from a story to the same shuffled tokens or a repeated word. The scope replays the output of the measured attention matrix applied to a test tone in one hypothetical value channel. It isolates token mixing. These curves are not end-to-end frequency responses of a whole transformer.

**Try L19H4 at 64 cycles.** It sends nearly the whole alternating wave to a constant level by attending to the first token. L0H3 preserves most of the wave. L4H1 smooths it. The distinction between total output and output at the original frequency is why the EQ analogy is useful and incomplete. The results do not support a simple claim that upper layers restore fine detail.

**Compose operations** tests six Qwen3-4B signals. With the original settings, two decoded calls solved only 1 of 36 mixed-task chains. Selecting each task’s settings separately on development words raised that to 30/36. The follow-up was informed by the first failure. In one pass with the selected signals, only opposite plus past had hits (6/12, including win → lost and buy → sold). This small result does not establish how the model arrived at the answer. All three other one-pass combinations scored zero.


## Experiment 03 · Can one signal retrieve an opposite?

[Open the interactive lab](opposite.html) · [Interpretation and controls](OP_SUMMARY.md) · [Every test answer](OPPOSITE_RESULTS.md) · [Claude's overnight audit](OP_AUDIT_RESULTS.md)

The shared intervention beat the strongest arithmetic comparison, **110 vs 74 correct out of 138**. A mismatched list also reached 110. Of those hits, 107 were shared. That tie survived only for one of seven mismatched orders. The test measures retrieval in a pretrained model. It does not show a universal operator or establish that the pairing never matters.

The most informative example comes from an exploratory follow-up. For light, the same signal returned heavy when the cue was weight and dark when it was brightness. None of seven mismatched signals got both right. Across 20 cues the real signal scored 15, the best mismatch 13 and the cue alone 9 after filtering. The examples include known errors and training words. They are separate from the held-out test. The next question is whether changing the relation while holding the words and their frequencies fixed consistently changes the answers.

### Reproduce 03

Use the local snapshot and dependency checkout defined below. Run op_static.py, op_model.py, op_audit.py and op_sense_controls.py with the snapshot folder as the first argument. The last script runs the meaning probes and then their controls. Use the CUDA environment for model scripts. Run op_paint.py with the PaintBySlidingConcepts2 path. Finally run op_extra.py and op_report.py without arguments. The second writes op_data.js and the portable OppositeLab.html one level up. The original audit is preserved as written before the later cue tests. Only load tensor files from trusted sources.


## Experiment 02 · Can you borrow a turn?

[Open the split-screen viewer](turn.html) · [Frozen test](TURN_PLAN.md) · [All results](TURN_RESULTS.md) · [Exploratory controls](FOLLOWUP.md)

In the block-8 slot, rotate the centered state of ancient using a turn constructed only from old and new. Then let the remaining Qwen blocks and FLUX process the result. The intervention has no access to the modern state. This is a within-model operation, distinct from a learned alignment across models.

| Ancient | Borrow old → new | Reverse | Explicit modern |
|---|---|---|---|
| ![Stone arch](turns/bridge_11_ancient.jpg) | ![Suspension bridge](turns/bridge_11_old-new.jpg) | ![Reverse control](turns/bridge_11_new-old.jpg) | ![Modern comparator](turns/bridge_11_modern.jpg) |

The bridge at seed 11 is a selected illustration. Across all three structures and all three seeds, the forward intervention improved the modern-minus-ancient margin over unchanged and reverse in **9/9 cases**. The intended object won the three-label comparison in 8/9 cases. House 37 scored higher for lighthouse. Explicit modern won against unchanged in all nine. Each of the four original lighthouse references at seeds 11 and 37 reproduced byte-for-byte.

All three houses and all three bridges finished on the modern side. The three lighthouses stayed on the ancient side. The mean gain of 21.58 thousandths combines an increase of 7.80 in the modern score with a decrease of 13.79 in ancient, subject to rounding. Modern itself rose in 7/9 cases. The centered angle to modern actually grew from 45.63° to 49.43°. A higher image score can coexist with greater angular distance in this representation.

**The simpler controls did better.** At the same 33.914° displacement, heading toward new alone raised the margin by 30.41 thousandths, and following new minus old raised it by 27.13. Each beat the rotation in eight of nine scenes. The endpoint gained mostly through reducing ancient. These post-hoc controls weaken the claim that a special rotation is needed.

These measurements concern one donor relation, three nouns, three seeds and a particular readout. They do not establish that a rotation is necessary or that the relation transfers generally.

## Experiment 01 · What happened on screen

- The original knob kept SigLIP on the ancient side in **12 of 12** mild-negative frames (−0.6 through −0.1). The changes relative to the zero knob varied. At −2, the positive margins belong to an indoor chandelier and an illustrated globe. The lighthouse has disappeared. Explicitly modern free prompts scored on the modern side in all six cases.
- With true slot extrapolation at −0.1, −0.35 and −0.6, both minus ancient and minus modern gave a small shift toward ancient relative to the thing baseline on both seeds. The fixed-radius arc for ancient also missed a consistent modern reading. These are small, context-dependent differences.
- The six modifiers looked much more alike at −2 than at +2. Mean pairwise SigLIP similarities were 0.986 vs 0.916 and 0.990 vs 0.920. RGB distances were 17.4 vs 84.8 and 19.8 vs 88.5. Shared noise and a shared scene make similarity likely. The same-seed comparison across signs is the interesting part. This does not show convergence to one universal image.
- These two seeds do not settle what happened at the original session's exact settings. The most useful follow-up would be a blinded architectural-age comparison restricted to frames where the lighthouse survives.

## Vocabulary sanity check

Antonyms often occur in similar contexts. Their proximity is a known feature of distributional representations, documented even before word2vec. See [Computing Word-Pair Antonymy (2008)](https://aclanthology.org/D08-1103/) and [Unraveling Antonym’s Word Vectors through a Siamese-like Network (2019)](https://aclanthology.org/P19-1319/). The comparison with mismatched words tests relatedness. It does not distinguish an antonym from a synonym or another related word.

The nearest token to minus ancient is **rep** (cosine 0.0639). Modern ranks **23,767th** there, but **23rd** in the positive direction. Ancient and modern make an angle of 77.99°, a long way from 180°. Across 27 hand-selected English contrasts, the median partner rank is 14 in the positive direction. The median for all 702 mismatched pairs is 2,939. These are exploratory examples selected with knowledge of some results. They cannot estimate the prevalence of this pattern across language.

The **Word map** gives each pair its own coordinate system. Take two unit vectors a and b. Their sum and difference are orthogonal. Keep the sum component and reverse the difference to reflect a onto b. Negate both components and the result points elsewhere. The reflection uses the answer to construct the axis. It explains a distinction but cannot discover a new opposite.

## Exploratory transfer across pairs

**Transfer** tests whether a turn constructed from one pair moves a related word. Fit the shortest rotation carrying old to new in their two-dimensional plane. Leave the perpendicular space unchanged. Apply that rotation to ancient. The operation has no access to modern. Then rank modern using the rotated vector against the full candidate bank.

| Donor turn | Source | Scored partner | Before | After |
|---|---|---|---:|---:|
| old → new | ancient | modern | 23 | 10 |
| ancient → modern | old | new | 20 | 12 |
| night → day | dark | bright | 8 | 8 |

Old → new is the only one of 26 other turns that improved the rank of modern for ancient. Ancient itself remains first. Of all 702 off-diagonal transfers, 128 improve, 472 tie, 102 worsen. These are dependent comparisons. Exploring them does not establish a universal antonym operator.

## Does rotation beat a simpler word operation?

The follow-up [vocabulary controls](text_controls.json) compare movements of equal angular size. Lower rank means closer to the desired partner. Source words remain in the search.

| Borrowed pair | Scored pair | No step | Rotation | Reverse | Equal-angle offset | Equal-angle endpoint |
|---|---|---:|---:|---:|---:|---:|
| old → new | ancient → modern | 23 | 10 | 36 | 11 | 19 |
| ancient → modern | old → new | 20 | 12 | 16 | 12 | 17 |

An offset step follows the component of the normalized donor difference tangent to the source. The endpoint step uses only the destination word. Both match the angular movement of the rotation. The offset all but ties the rotation. For ancient, the endpoint even has slightly higher cosine with modern (0.22485 vs 0.22401) while ranking it lower, because other words also move up. Rank measures competition among words. These two examples do not establish a special advantage for rotation.

Run text_controls.py with the same snapshot as lexicon.py to regenerate the scores.


## What the camera measures

- **Lighthouse** fixes the four default slot words, seed and sampler. It adds the centered ancient direction after block 7 at every position including the sealed tail, and also during slot extraction. Strength is in units of the original median residual norm. The fine sweep runs from −0.6 to −0.1 in steps of 0.1 inside a wider −2 to +2 sweep.
- **Slot atlas** directly overwrites one slot after block 8 with (1−t) h(thing) + t h(word). Each h is the final token state from “a photograph of the WORD”. No additive knob. The six modifiers share golden / variable / coastal / lighthouse. The two nouns use golden / quiet / coastal / variable. “Thing” is one chosen reference, not a universal semantic origin. Zero frames are shared within a context and seed.
- **Rotation** follows the great circle from the direction of thing toward ancient, at the norm of thing. The linear sweep and arc match at zero and in direction at +1. They differ in norm and angular speed. The comparator at right explicitly supplies modern at +1. No modern signal enters the ancient trajectories.
- **Controls** cross three free prompts with six treatments. Plain, explicitly ancient, ancient with a −1 ancient knob, plain with a −1 ancient knob, plain with a +1 modern knob, explicitly modern. The prompts and order are in paint.py.
- **Readout** uses google/siglip-base-patch16-224 on the saved JPEGs. Each label is embedded as “a photograph of LABEL”. The modern score minus the ancient score is a relative preference between two labels. Both can fit poorly when the object disappears. The largest gain measures a change against the same seed at zero. Inspect the images before interpreting this as a change in architectural age. **Text hits and image labels have different candidate banks**. A mismatch alone cannot show disagreement between models.

[Paired scores](RESULTS.md) · [Raw image measurements](scores.json) · [Text ranks](text.json) · [Rotation results](transfer.json)

## Three different meanings of rotation

Murphy and Brostow, *The Platonic Representation Hypothesis in Jacobian-Space* (supplied preprint 2611.33304v1, Fig. 1), align **different models** with a rotation learned from many corresponding word effects. They use directions obtained via a context-averaged Jacobian. Our text transfer rotates **within one vocabulary**. Our visual arc rotates **one intermediate slot**. Neither is a replication of the paper. Neither uses the rotary positional clock.

In [the Klein pipeline](https://huggingface.co/docs/diffusers/en/api/pipelines/flux2), Qwen3 supplies conditioning to the image generator. Here the generator receives states after blocks 8, 17 and 26. The edited block-8 state also continues through later Qwen blocks. The generated picture goes to a separate SigLIP observer. Nothing sends that picture back into Qwen. This architecture alone does not establish whether the two weight sets were jointly updated during training.

## Reproduce

Use the CUDA environment for PaintBySlidingConcepts2, checked out at 0a2ca104b2781bae80fcb5c268feb1d0116a86cd. Set HF_HOME to a populated local Hugging Face cache. The rendering scripts run offline and default to E:/Antti-HuggingFace. The original source stays unchanged. Python 3.13 with CUDA PyTorch, bitsandbytes NF4 Qwen3-4B, FLUX.2 klein 4B, 512 square, 4 steps, guidance 1, seeds 11 and 37. The local checkpoint snapshot was e7b7dc27f91deacad38e78976d1f2b499d76a294. Hardware and library versions can affect exact pixels.

```powershell
$base = 'D:/anttiluode/PaintBySlidingConcepts2'
$snapshot = 'E:/Antti-HuggingFace/hub/models--black-forest-labs--FLUX.2-klein-4B/snapshots/e7b7dc27f91deacad38e78976d1f2b499d76a294'
python lexicon.py $snapshot
python check.py
py -3.13 paint.py $base
py -3.13 slots.py $base
py -3.13 score.py $base
python report.py
python build.py
```

The two renderers skip existing JPEGs. Use an empty shots and frames directory in a fresh copy for a full rerender. The report checks all 222 files including shared zero controls. build.py writes data.js and a portable HTML copy one level above the repository.

Text rankings use the original BF16 tied token row multiplied by the final normalization gain, centered on the first 2,000 eligible vocabulary entries and normalized. Candidates are 23,789 leading-space lowercase ASCII tokens of 3–12 letters, including fragments. The source itself counts in the rank. Lighthouse and stormy use normalized averages of normalized token vectors. This is a geometric readout without a language-model forward pass. The visual branch uses the quantized encoder and last-token slot states. These are separate measurements.
