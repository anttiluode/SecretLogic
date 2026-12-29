# Paired measurements

All entries below are cosine differences multiplied by 1,000 for readability, except the last two tables. Each image is paired with its own seed. Two seeds give an exploratory check only.

## Original knob, modern minus ancient

| Strength | 11 | 37 |
|---:|---:|---:|
| -2 | +9.32 | +0.08 |
| -1 | -12.73 | -22.02 |
| -0.6 | -20.10 | -17.29 |
| -0.5 | -13.81 | -11.72 |
| -0.4 | -23.74 | -11.17 |
| -0.3 | -13.47 | -11.57 |
| -0.2 | -15.70 | -14.24 |
| -0.1 | -21.83 | -10.52 |
| 0 | -16.31 | -11.13 |
| 0.5 | -23.55 | -14.96 |
| 1 | -16.28 | -22.24 |
| 2 | -10.71 | -37.32 |

## Slot trajectories, modern minus ancient

| Travel | Line 11 | Arc 11 | Line 37 | Arc 37 |
|---:|---:|---:|---:|---:|
| -2 | -2.92 | +8.84 | -5.64 | -15.15 |
| -1 | -4.52 | -6.00 | -4.34 | -8.42 |
| -0.6 | -8.03 | -8.43 | -1.81 | -3.68 |
| -0.35 | -6.67 | -5.50 | -2.31 | -6.21 |
| -0.1 | -7.74 | -7.26 | -0.07 | -1.81 |
| 0 | -5.85 | -5.85 | +0.11 | +0.11 |
| 0.5 | -8.39 | -6.81 | -2.24 | -3.28 |
| 1 | -16.31 | -15.65 | -11.13 | -9.78 |
| 2 | -14.20 | -3.33 | -15.03 | -7.01 |

## Free prompts, modern minus ancient

| Scene | Plain | Ancient | Ancient minus ancient | Plain minus ancient | Plain plus modern | Modern |
|---:|---:|---:|---:|---:|---:|---:|
| lighthouse 11 | +10.48 | -5.15 | -21.53 | +6.52 | +13.59 | +12.53 |
| lighthouse 37 | -8.33 | -20.40 | -18.04 | -3.63 | +0.86 | +10.08 |
| bridge 11 | +9.36 | -35.56 | -23.56 | +6.89 | +3.93 | +16.41 |
| bridge 37 | -3.27 | -33.95 | -17.66 | -14.17 | +0.11 | +15.74 |
| house 11 | +34.52 | -38.71 | -19.60 | +36.23 | +12.99 | +53.74 |
| house 37 | +10.64 | -39.97 | -25.91 | +14.82 | +4.28 | +43.45 |

## Change in partner minus source from neutral

| Source → partner (seed) | −2 | −1 | −0.6 | −0.35 | −0.1 | +1 |
|---:|---:|---:|---:|---:|---:|---:|
| ancient → modern (11) | +2.93 | +1.33 | -2.18 | -0.82 | -1.88 | -10.45 |
| ancient → modern (37) | -5.75 | -4.46 | -1.92 | -2.42 | -0.19 | -11.24 |
| modern → ancient (11) | -2.23 | +0.14 | +3.48 | +2.58 | +0.03 | -11.79 |
| modern → ancient (37) | +3.03 | +5.63 | +2.03 | +2.58 | +0.73 | -6.47 |
| day → night (11) | -0.01 | +0.83 | -1.82 | -0.44 | +0.33 | -3.28 |
| day → night (37) | +1.49 | +2.64 | +2.29 | -0.30 | -0.71 | +1.06 |
| night → day (11) | -0.57 | +2.36 | +1.98 | +1.35 | -1.53 | -65.23 |
| night → day (37) | -1.86 | -5.63 | -2.22 | -1.33 | -0.10 | -76.54 |
| dark → bright (11) | +0.07 | +1.81 | +2.19 | +1.92 | -0.03 | -39.51 |
| dark → bright (37) | -1.43 | -0.47 | -0.59 | +1.89 | +0.64 | -20.38 |
| bright → dark (11) | -2.09 | -0.72 | -1.44 | -2.27 | -1.23 | +15.68 |
| bright → dark (37) | +0.50 | +0.37 | -1.18 | -0.42 | -0.11 | +0.25 |

## Mean cross-word image similarity

Mean of 15 pairwise SigLIP cosines across six modifiers. All six zero inputs match by construction.

| Travel | 11 | 37 |
|---:|---:|---:|
| -2 | 0.9858 | 0.9899 |
| -1 | 0.9873 | 0.9904 |
| -0.6 | 0.9908 | 0.9945 |
| -0.35 | 0.9936 | 0.9970 |
| -0.1 | 0.9977 | 0.9990 |
| 0 | 1.0000 | 1.0000 |
| 0.5 | 0.9852 | 0.9918 |
| 1 | 0.9241 | 0.9311 |
| 2 | 0.9159 | 0.9202 |

## Mean pairwise RGB distance

Same 15 comparisons per seed as above. Each distance is the root mean square difference of 8-bit RGB levels on the saved JPEGs. Smaller means more alike.

| Travel | 11 | 37 |
|---:|---:|---:|
| -2 | 17.407 | 19.778 |
| -1 | 17.69 | 20.459 |
| -0.6 | 14.087 | 12.057 |
| -0.35 | 11.327 | 6.867 |
| -0.1 | 4.279 | 3.024 |
| 0 | 0.0 | 0.0 |
| 0.5 | 18.785 | 19.731 |
| 1 | 80.876 | 85.493 |
| 2 | 84.798 | 88.486 |
