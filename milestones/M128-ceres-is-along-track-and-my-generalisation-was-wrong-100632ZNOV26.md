# M128 — CERES IS 99.9% ALONG-TRACK. AND MY GENERALISATION OF THAT WAS WRONG.

`100632Z NOV 26` · branch `z/native-golden` · parent `9bba242`

---

## ⛔ FIRST, AGAINST MYSELF

One message after measuring Ceres I wrote that the along-track finding *"reframes M123's
cause NOT IDENTIFIED for every body."* **The ten-body measurement partly contradicts that
and I am leading with the correction.** The benchmark is **not** uniformly along-track.

---

## WHAT STANDS: CERES IS A PHASE ERROR, NOT A RADIAL ONE

Residual decomposed in the body's own frame at the final epoch:

| body | P err % | \|dr\| km | radial | **along** | cross | along/\|dr\| |
|---|---|---|---|---|---|---|
| **CERES** | +0.0969% | 4,714,167 | −237,403 | **−4,707,693** | +68,081 | **0.999** |
| PHAETHON | +0.0133% | 67,768 | −9,359 | −44,550 | −50,201 | 0.657 |
| MARS | −0.0064% | 126,161 | −24,592 | +123,738 | +877 | 0.981 |
| MERCURY | −0.0002% | 32,161 | +4,725 | +31,812 | +190 | 0.989 |

⇒⇒ **Ceres's residual is 4,707,693 of 4,714,167 km along-track — 99.9%.** It is a
**phase/timing** error, not a radial one.

⚑⚑ **THAT IS WHY EVERY PERTURBATION HYPOTHESIS FAILED: THEY WERE ALL LOOKING IN THE WRONG
COMPONENT.** Force ratio, barycentre, short arc and asteroid-belt perturbation (M123, M127)
were all explanations for a *radial* discrepancy. The radial part is **−237,403 km, 5% of
the total.** I spent four hypotheses on 5% of the signal.

---

## WHAT DOES *NOT* STAND: "IT IS ALL A PERIOD ERROR"

All ten bodies, with the along-track share, the linearity of its growth, and what a pure
period error *predicts*:

| body | along/\|dr\| | R² linear | \|dr\| km | predicted from P err |
|---|---|---|---|---|
| MERCURY | 0.989 | 0.8227 | 32,161 | 13,062 |
| **VENUS** | 0.999 | 0.9375 | 89,786 | **85,995** |
| **EMB** | 0.991 | 0.6852 | 61,726 | **60,340** |
| MARS | 0.981 | 0.5603 | 126,161 | 193,965 |
| CERES | 0.999 | 0.7161 | 4,714,167 | 2,186,936 |
| JUPITER | 0.910 | 0.6840 | 797,360 | 120,525 |
| SATURN | **0.448** | 0.7425 | 3,372,000 | 7,961,114 |
| NEPTUNE | **0.606** | 0.9237 | 1,707,152 | 4,643,984 |
| ICARUS | 0.802 | **−0.1221** | 76,115 | 934,340 |
| PHAETHON | 0.657 | 0.4751 | 67,768 | 444,604 |

⛔ **Three things kill the general claim:**
1. **Saturn 0.448 and Neptune 0.606 are NOT along-track dominated.** Their residuals are
   roughly half or more radial/cross-track.
2. **The period-error prediction is excellent for exactly two bodies** — Venus (4% off) and
   EMB (2% off) — and misses by **2× to 12×** on the other eight. For Ceres it accounts for
   **46%** of the magnitude, not all of it.
3. **Icarus's R² is −0.1221, worse than a constant fit.** Its along-track residual
   *oscillates* rather than growing. For a body at e=0.827 that is what should happen — the
   along-track rate varies enormously around the orbit — so a single-epoch decomposition is
   not representative for high-e orbits, and I should not have treated all ten alike.

---

## THE STATE OF THE CERES QUESTION

**Component: IDENTIFIED. Along-track, 99.9%.** That is a real narrowing and it retires four
hypotheses by showing they addressed the wrong 5%.

**Magnitude: NOT IDENTIFIED.** The period error (+0.0969%, 13× the next worst body) accounts
for 2.19e6 km of the measured 4.71e6 km. **The remaining 2.5e6 km of along-track error is
unexplained.**

⚑ The sharp question is now narrow enough to be worth asking precisely: *what makes Ceres's
osculating period differ from its mean period by 0.0969% when Mars's differs by 0.0064%?*
That is a question about osculating-vs-mean elements, not about which perturber is nearby —
and it is the first Ceres question I have that is about the right component.

⛔ **NOT A FIT ANYWHERE HERE.** The decomposition is a projection onto the body's own
`(r̂, â, ĉ)` frame from the real state vector. The period prediction is computed from the
recovered `a` and the published period — no free parameter was adjusted.

⛔ NO PAR, NO BITSTREAM, NO SILICON. No RTL changed; this milestone is measurement and one
retraction.
