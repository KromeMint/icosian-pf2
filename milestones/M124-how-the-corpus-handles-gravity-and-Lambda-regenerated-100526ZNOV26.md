# M124 — HOW THE CORPUS HANDLES GRAVITY, AND Λ REGENERATED FROM MY OWN 120 VERTICES

`100526Z NOV 26` · branch `z/native-golden` · parent `d9eec57`

CO: *"look at how we handle the gravity in the field equations doc in OUR corpus please."*

Source: `PrimeFramework/_sidecars/CurrentNewTheoryV_9(RealMass)/C-PrimeFramework_FieldEquationsV_3.docx.md`
(F6, F10, F11, F17, the contamination audit) and
`_sidecars/Corpus To Be Consolidated/3 - C-PrimeFramework_NotationReference.docx.md`.

---

## 1. WHAT THE FRAMEWORK'S GRAVITY ACTUALLY IS

**F11 — Native Regge–Einstein equation (three-field coupling):**
```
(curv_e − Λ) = G_nat · ρ̂_e
Λ = 2π/3          G_nat = κ/gap = 2φ²π²/9          ρ̂_e = S(ρ_e‖Haar) − ⟨S⟩
```

Three structural facts, and they decide what I can and cannot take from it:

1. **It is a PER-EDGE DEVIATION LAW, not a force between bodies.** `curv_e` is the curvature
   at an edge, `Λ` the vacuum development per edge. **There is no `r`, no `r²`, no distance
   anywhere in F11.**

2. ⚑⚑⚑ **THE SOURCE IS A MEAN-SUBTRACTED RELATIVE ENTROPY, NOT A MASS.**
   `ρ̂_e = S(ρ_e‖Haar) − ⟨S⟩`. Mean-subtracted ⇒ **it sums to zero over edges by
   construction** ⇒ **a source that sums to zero CANNOT PRODUCE A MONOPOLE.**
   ⇒⇒ **F11 structurally cannot yield a 1/r² central force — by construction, not by
   omission.** That is a stronger and cleaner statement than the work order's prose version
   of the same division of labour, and it is the mathematical reason `GM` *must* be external.

3. **The documents grade it themselves, and the grades are the point:**
   - κ: *"number/Milnor identity (**gravity reading conjectural**)"* — THEOREM (number)
   - F11: *"the equation is that definition rearranged and is **NOT an independent
     prediction** (referee G9)… a defining relation among the three native fields, **not an
     independent law**"*
   - Contamination audit: *"**No equation is founded on mass–energy equivalence**… Measured
     masses appear nowhere in a derivation — **only as checks**."*
   - F17: *"Masses enter only as checks."*

⇒ **The work order's STRUCK item 2 is confirmed verbatim by the source.** Using `MU` and
`J2` as external calibration is the architecture, not drift. M20's "GM is not external"
stays retracted.

⇒⇒ **AND IT SETTLES WHAT I WAS ACTUALLY HUNTING.** I went into the corpus looking for a
gravity term that would explain M123's unidentified residual. **There isn't one, and the
corpus says so in its own grading.** The framework supplies the carrier, the tick, ℤ[φ]
arithmetic, the invariants and the FORM. It does not supply a two-body force law.

### ⚠ A DIVERGENCE BETWEEN TWO CORPUS DOCUMENTS — FLAGGED, NOT RESOLVED

| document | grade of the coupling |
|---|---|
| `FieldEquationsV_3` | *"G_nat := κ/gap is a **DEFINITION**… NOT an independent prediction (referee G9)"* |
| `NotationReference` | *"the coupling itself is **the R40 identity, no longer a bare definition** (G9 narrowed)"* |

Both still grade the teleparallel/**gravity reading as CONJECTURE**. The work order quotes
the DEFINITION grading. **Which is current is the CO's call — I am recording the divergence
and changing nothing on the strength of it.**

⚑ Two further NotationReference statements worth having on record:
- *"The Schläfli identity ΣL dθ = 0 is **TRIVIAL** (dθ ≡ 0 for a constant group-valued
  development: 0 = 0), **NOT a nontrivial Bianchi check**."*
- *"**‖ρ̂‖² monotone is a genuine 2nd-law statement.**"*

---

## 2. ⚑⚑⚑ Λ, κ AND G_nat REGENERATED FROM MY OWN CARRIER — 720/720

The corpus construction, verbatim: the development is the group commutator of consecutive
edge-transports as the **FORWARD index-ordered product** `P = ∏ q(L_i, L_{i+1})` with
`q(v,w) = w·v̄`, around the codim-2 edge-link of **5 cyclically-ordered** common neighbours.

| quantity | measured on my plate | corpus |
|---|---|---|
| edges | **720** | 720 |
| edge-link size | **5 on every edge** | 5 |
| links not a single cycle | **0** | — |
| **Re(P)** | **−0.5 on all 720** | −½ |
| **θ_dev** | **120.0° on all 720** | 120° = 2π/3 = **Λ** |
| κ = ¼(2π/3)² = (π/3)² | **1.096622711** | 1.096623 |
| gap = 1/(2φ²) | 0.190983006 | — |
| **G_nat = κ/gap** | **5.741991062** | 5.741991 = **2φ²π²/9** |
| triangle development | **tr R = +1.618034 = φ, θ = 71.999994°** | 2π/5 = 72° |
| proper holonomy (flatness) | **Re = +1.000000025, \|vec\| = 1.36e-16** | = I, flat |

⚑ **NEGATIVE CONTROL FIRES:** the **index-ordered** (not cyclically ordered) product reads
**72°, not 120°**. Without it "cyclic ordering matters" would be unfalsifiable — and cyclic
ordering was exactly my bug.

⚑ Adjacency is taken from the **exact ℤ[φ] limbs** (`qdot == TARGET`), never a float
tolerance; degree census `{12: 120}`. Floats are used for the *angle* only, which is correct
— the angle is transcendental, the adjacency is not.

⇒⇒ So the framework's gravity sector is now something I **regenerate**, not something I
quote. Kept as `host/verify_framework_gravity.py`.

---

## ⛔ TWO ORDERING ERRORS OF MINE, BOTH CAUGHT BY KNOWN-ANSWER CONTROLS

1. **The proper holonomy telescopes to I and needs RIGHT-TO-LEFT.** My left-to-right product
   read `Re = +0.809, |vec| = 0.588`. **The flatness control — answer known exactly, `I` —
   caught it.** Without it I would have reported "I cannot reproduce Λ" and implicitly
   blamed the corpus.
2. **The development is the FORWARD product and needs the link CYCLICALLY ORDERED.** I first
   had the direction right and the ordering wrong; then "fixed" the direction and broke it.
   **The stated target `Re(P) = −½` caught that one.**

⇒ **They are two different products and I conflated them.** Quaternions do not commute, so
"the product around the triangle" is not one object. ⚑ This is the work order's rule paying
off twice in one measurement: *find the setting where the answer is known in closed form,
and RUN IT.*

⛔ And once this watch my own `grep` filter swallowed a traceback and printed nothing —
a suppressed error reading as an empty result. Output now goes to a file, because importing
`plate` prints its own self-test and filtering stdout is how I lost the error.

---

## WHAT THIS CHANGES FOR THE BUILD

**Nothing in the RTL, and that is the finding.** The corpus does not have the missing force
term; `GM`/`J2` as external calibration is correct by design. M123's residual cause remains
**NOT IDENTIFIED**, and the corpus is not where the answer is.

⚑ What it *does* give me that I did not have: **Λ, κ and G_nat are regenerable from the same
120 vertices the tick runs on**, with controls — so any future claim that couples the
guidance model to the framework's gravity sector starts from a verified base rather than a
quoted constant.

**NO PAR, NO BITSTREAM, NO SILICON.**
