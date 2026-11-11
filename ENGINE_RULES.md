# ENGINE RULES — binding on everything in `pf/`

**Set by the CO, `111138Z NOV 26`, in his words.** This file governs the engine. A module that
violates a rule here is wrong even if every gate passes.

---

## 1. NATIVE TO THE PRIME FRAMEWORK
> *"remain native to the Prime Framework physics concepts, keep true the axiom"*

The framework supplies the carrier, the tick, ℤ[φ] arithmetic, the invariants and the FORM.
Concepts come from the corpus, not from my vocabulary for them.

## 2. ⛔ NO MASS-ENERGY EQUIVALENCE
> *"no mass-energy equivalence"*

Not as a derivation step, not as a unit conversion, not as an aside. F15's audit reads
*"clean (NO MASS INPUT)"* and the irrep weights `{12,4,4,0}` are **DIMENSIONLESS**.

## 3. ⛔ NO IMPORTING THE STANDARD MODEL
> *"no importing SM, SM is for comparison purposes only, never a part of a derivation unless
> we have independently derived a matching equation or equivalency in our native model"*

SM may appear **only** as an external witness, labelled as such. It may enter a derivation
**only after** the same equation has been derived natively — and then the native derivation is
the source and the SM form is the check.
⚑ Precedent: F9 derives `Q = 1/3 + A²/6` from `Σcos=0, Σcos²=3/2` over C₃. **Koide 1981 is a
SECOND, INDEPENDENT ARRIVAL at the same number, not our input.** `pf/provenance.py` enforces
this mechanically: `predict()` refuses any value whose path carries a MEASURED-TARGET.
⛔ Counter-example kept as a warning: `sin²θ_W = 1/φ³` agrees to two digits and is **121.20σ
out**, because F17's own row says the exponent was fixed by *inversion-then-match*. The
measurement selected it, so the agreement carries no information.

## 4. ⛔ NO VON NEUMANN ARITHMETIC — USE THE GEOMETRY
> *"No von neumann arithmetic/adders, use the geometry"*

**The signature is `state <= TABLE[state]`** — the next value of the state coming out of a
table indexed by the state. `pf/sweep_vonneumann.py` grades every constant-array read:
- **ELABORATION** (loop variable, unrolled) — free, a literal in the source
- **CONTENT-DERIVED** (`RHO_A[cls]` with `cls` off the limbs) — a mux on a property of the datum
- **LABEL-INDEXED / LABEL-WALK** — ⛔ forbidden
A testbench's constant array is an **oracle**, not a datapath, and does not count.

## 5. STAY IN THE STRING MATH
> *"stay native to the string math quaternion and golden fundamentals"*

ℤ[φ] limb pairs; `φ² = φ+1`; `×φ = (a,b)→(b,a+b)` is **one add**; `σ(a,b) = (a+b,−b)`.
ℤ[ω] for colour: `ω² = −ω−1`; `×ω = (a,b)→(−b,a−b)` is **one subtract**.
Quaternion inverse = **conjugate**, so `C⁻¹ = g5bar·q·g6bar` costs three sign flips.
Exact `Fraction`/`Q5`/`Zw` only; `approx()` is the single **named** float exit.

## 6. ⛔⛔ DON'T BUILD CALCULATORS FOR WHAT THE GEOMETRY SOLVES FREELY
> *"Don't build calculators for things the geometry solves for us freely in its structure"*

**The sharpest rule here, and it caught my own code the hour it was written.**
`pf/field.py` solved `(I−P+Π)x = s` by **Gaussian elimination on 9 unknowns** — when the
spectrum already hands over the answer: the nine retention times `τ_d = 1/(1−μ_d)` ARE the
resolvent (R40 C6 gates `1 − 1/τ_d == λ_d/12` itself). The solve is **nine multiplications**,
not an elimination. See `pf/resolvent.py`.
⇒ Before writing a routine, ask what the structure already returns. The elimination was
correct and it was still the wrong shape.

## 7. MILESTONES AND HISTORY
> *"keep milestones and track changes and don't erase history without a good reason
> (minor changes, typos etc)"*

- `MILESTONES/` is **append-only**. One file per milestone, DTG-stamped from
  `05 HAIL - DESK/02 HAIL - TOOLS/dtg`, **never from feel**.
- Deletion check on every commit: `git diff --diff-filter=D --name-only`.
- No force-push, no rebase, no amend-after-push, no overwriting a report file.
- Superseded work is **retained and marked superseded**, not removed. The orbit files under
  `host/` are stood down on the CO's order `111108Z` and remain on disk as record.
- Corrections are made **in place with the measurement that forced them recorded beside the
  claim** — see `pf/field.py`'s corrected "nine channels" gate and
  `memory/orbit-engine-was-already-the-native-build.md`.

---

## STANDING PRACTICE THAT SUPPORTS THE RULES
- **No PASS without a fired fault** (`pf/gate.py`): PASS · UNCONTROLLED · FAULT-DID-NOT-FIRE ·
  FAIL. A gate with no control is not a gate.
- **Exact counts on structure, never inequalities.** `fold_cnt == 2`, not `>= 1`.
- **Run the zero control** — the setting where the answer is known in closed form.
- **My search's edge is not the thing's edge.** Three false-absence failures in one audit this
  watch; fix the instrument before believing a negative.
- **Check the repo before claiming something is not built.** Thirteen re-derivations avoided or
  caught this watch; the grep costs one command.
