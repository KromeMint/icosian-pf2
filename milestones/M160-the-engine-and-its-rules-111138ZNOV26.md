# M160 — THE ENGINE, AND THE RULES THAT NOW GOVERN IT
`111138Z NOV 26` · `icosian-pf2`, branch `pf2/levels` · 21 commits, **+4,418 / −0**, zero deletions

The CO handed over the engine with standing rules (`ENGINE_RULES.md`). **The first thing they
caught was my own code**, and that is recorded below rather than quietly fixed.

---

## WHAT THE ENGINE IS — 14 suites, 107 gates, all rc=0, 0 FAIL / 0 UNCONTROLLED / 0 non-firing

| module | what it establishes |
|---|---|
| `carrier.py` | the 120 as **data** — no `.index`, class off its own limbs, adjacency a predicate |
| `levels.py` | NODE/EDGE/FACE/CELL/CLASS/IRREP as types; **codim earned, not invented** |
| `exact.py` | ℚ(φ) and ℤ[ω]; `approx()` the single **named** float exit |
| `field.py` | F11 as a solver; retained as the **independent witness** to `resolvent.py` |
| `resolvent.py` | **the solve is NINE MULTIPLICATIONS** — rule 6 applied to my own elimination |
| `observables.py` | the nine channels **are** the nine irreps (Schur); F15's weights derived |
| `colour.py` | colour = **(3,3′)**, the inner ℤ/3, on the unique order-3 class |
| `weyl.py` | **R20 and R18 are one statement** — D is an order-3 element's image in (3,3′) |
| `sectors.py` | vector/spinor by central character; conjugation **cannot** leave the vector side |
| `topology.py` | `χ = V−E+F−C = 0` **selects** S³, fixing edge codim 2 / vertex codim 3 |
| `kernel.py` | rank 95; `A·P₅ = 0` on 14,400 ⇒ `ker(A) = image(P₅)` **exactly** |
| `htheorem.py` | contraction at φ/2; **F11's "gap" IS the spectral gap** |
| `evolve.py` | the tick as evolution; **free inverse**; retraction of my "nine channels" claim |
| `two_fields.py` | ω enters via the tick's **order-3** part; complementary ramification |
| `gate.py` · `provenance.py` · `sweep_vonneumann.py` | the instruments |

---

## THE RESULTS THAT ARE NEW, NOT RE-DERIVED

⚑ **R40's retention times ARE the field propagator's poles.** R40 C6 gates `1 − 1/τ_d == λ_d/12`
itself, so `τ_d = 1/(1−μ_d)` is the resolvent and **`G_nat = κ·τ₂` is κ times a pole.**

⚑ **F11's "gap" is the SPECTRAL GAP.** `1 − φ/2` and `1/(2φ²)` are the *same element* of ℚ(φ).
So `G_nat = κ/gap` is **κ times the relaxation time** — the coupling's meaning, not just value.

⚑ **The characters on the generator class are UNITS in ℤ[φ]** (dim 5 exactly 0), which is *why*
the Galois norm collapses to `12/dim` and F15's `{12,4,4,0}` falls out. The corpus states the
nine values as a theorem; it does not say they are `12/dim` or why.

⚑ **One property does three jobs.** `S` is a single conjugacy class ⇒ the 9×9 reduction exists,
the tick respects it (`[C,P]=0`), and the channels are the irreps.

⚑ **The clock D is an order-3 carrier element's image in the colour triplet.** Trace 0 forces
`{1,ω,ω²}` (exhaustive over all 10 multisets), and both dim-3 characters vanish there.

---

## ⛔ WHAT I GOT WRONG, IN FULL

1. **"Statics and dynamics live in the same nine channels."** RETRACTED. The tick does **not**
   preserve class functions — **118/120** violations after one tick. It preserves the nine
   **isotypic blocks** (0/14,400). Two spaces, one index. *A shared index is not a shared space.*
2. **Gaussian elimination where the spectrum solves it free.** Rule 6, caught the same hour.
3. **The character table**: `M₁ = P` instead of `I` in Faddeev–LeVerrier — **every** root read
   nonzero, including μ=1, which *must* be an eigenvalue since P is row-stochastic.
4. **Per-node values compared against R40's CLASS SUMS**, asserted from memory rather than from
   the file that verified them. `20 × (−127/1800) = −127/90` exactly — the engine was right.
5. **The index audit's instrument was wrong three times**: hyphens excluded (170 false
   absences), only git repos searched, two repo paths stale. **Every error a false absence.**
6. **My memory index overstated my own conclusions twice** — the anomaly "SELECTS", and an
   orphaned memory asserting `orbit_engine.sv` is the native build when it is the label-walk one.
7. **My own docstring used "mass weights"** where the same file argues that word is the
   contamination F15 forbids.
8. **Thirteen re-derivations.** The ninth was an entire diagnosis already sitting in
   `tg_pair_native_sp.py`'s header, including the 4,094 km figure.

---

## OPEN, AND NOT PARKED QUIETLY
- **Orbit work stood down** (CO `111108Z`). Files retained. Item 1's blocker was cleared — the
  derived secular removal closes to 0.0055 with m=1 dominant — but a **3.35× magnitude gap**
  stands, and the norm difference does not explain it.
- **F14's anomaly**: escape 2 closed (the derived weight gives the same hard 0/19,683); the
  content-subset and per-irrep-triality escapes remain. **Not picking one — that is the fit.**
- **The four ρ̂ coefficients** are round to 0.01°, the signature of a tabulated input. `edge_level`
  shows the geometry is edge-transitive, so their variation must come from a **state**.
- **`force_class.vh`** has four recorded defects and is untouched. Unreachable, so no live harm.
- **The H-theorem's third clause** is verified; the corpus's "are one fact" now has evidence.
