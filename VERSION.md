# pf/ ENGINE — STATE AT `111352Z NOV 26`

Branch `pf2/levels`, forked from `icosian-physics-general` with all 75 commits preserved.
**36 commits since the fork · 47 files · +7,503 / −2 · ZERO files deleted.**
The two line-deletions are a wording correction in `host/gauge_fillout.py`, made in place with
the measurement that forced it recorded beside the original (ENGINE RULE 7).

## RUN IT

```bash
cd pf && for f in *.py; do python3 "$f"; done     # 30 suites, 203 gates, all rc=0
python3 pf/audit.py                                # nativity + contamination sweep
python3 pf/sweep_vonneumann.py                     # name->place sweep over 49 RTL modules
```

Every gate carries a **fault that must fire**. `pf/gate.py` has no PASS state without one:
`PASS · UNCONTROLLED · FAULT-DID-NOT-FIRE · FAIL`, and rc=1 on any of the last three.

## THE ENGINE

| module | what it establishes |
|---|---|
| `carrier` | the 120 as **data** — no `.index`, class off its own limbs, adjacency a predicate |
| `exact` | ℚ(φ) and ℤ[ω]; `approx()` the single **named** float exit |
| `levels` | NODE/EDGE/FACE/CELL/CLASS/IRREP as types; **codim earned, not invented** |
| `field` | F11 as a solver; retained as `resolvent`'s independent witness |
| `resolvent` | **the solve is NINE MULTIPLICATIONS** — RULE 6 applied to my own elimination |
| `observables` | the nine channels **are** the nine irreps (Schur); F15's weights derived |
| `braid` | one eigenvalue, two channels: mass Galois-**invariant**, amplification **covariant** |
| `colour` · `weyl` | colour = **(3,3′)**, inner ℤ/3; the clock D **is** an order-3 element's image |
| `sectors` | vector/spinor by central character; conjugation **cannot** leave the vector side |
| `link` · `kissing` | the vertex link **is** the icosahedron; the two golden rates are its edge and antipode |
| `topology` · `trichotomy` | `χ = 0` **selects** S³; `V(6−d) = 12` forces exactly three figures |
| `torsion` · `clifford` | both torsion sectors; Clifford on the Im map **1440/1440**, on transport **0/1440** |
| `hexad` | four 12-regular graphs; the quark hexad's **4:8** confirmed — with a mirror |
| `kernel` · `htheorem` | rank 95, `A·P₅ = 0` on 14,400; contraction at φ/2 |
| `coupling` · `gravity` | every constant in `G_nat` **measured or forced**; two constants, not three |
| `entropy` | `⟨S⟩ = (2/15)ln2 + (2/√5)lnφ` — a closed form where M154 left a decimal |
| `generation` · `hypercharge` · `phase` · `chebyshev` · `nonunify` · `two_fields` · `evolve` | the remaining rungs |
| `gate` · `provenance` · `audit` · `sweep_vonneumann` | the instruments |

## GOVERNING

`ENGINE_RULES.md` — the CO's seven rules, binding. Rule 6 (*"don't build calculators for what
the geometry solves freely"*) caught `field.py`'s Gaussian elimination the hour it was written.

## OPEN, AND NOT PARKED QUIETLY

- **Orbit work stood down** (CO `111108Z`); files retained under `host/`. Item 1's blocker was
  cleared but a **3.35× magnitude gap** stands and the norm difference does not explain it.
- **F17's frozen Ω_m row** reads 0.05σ; measurement gives **2.47σ**. The other two frozen rows
  agree with my bench, which is what makes the third informative. **Needs the CO's call.**
- **F14's anomaly**: escape 2 closed; content-subset and per-irrep-triality remain. R27 *does*
  state a content — but it is SM-named, so RULE 3 makes it comparison only.
- **The four ρ̂ coefficients** are round to 0.01°, the signature of a tabulated input.
  Edge-transitivity says their variation cannot come from the lattice.
- **R24 vs F16 wording**: "exactly two identifications" vs "the corpus's single priced
  assumption". Cannot both be totals. Flagged, not guessed.
- **The no-thirteenth** — the carrier quantifies the gap (slack 3.434949°); it does **not**
  close it. A metric-uniqueness question over all configurations, not claimed.
- **`force_class.vh`** has four recorded defects, unreachable, retained as record.

## ⛔ NO OUTSIDE PROSE — CO ORDER `120130Z`

*"lets not import prose from kevins repo, our work is our work, just stay native and we will
be fine."*

**Every quoted line from another repository has been removed from `pf/`.** `pf/hexad.py`,
`pf/kissing.py`, `pf/trichotomy.py` and `pf/colourseat.py` each carried outside text and each
now states its claim in our own terms, measured on our own carrier, with the removal recorded
in the file. `host/notation_map.py` and `host/arbiter_loops.py` were written under the earlier
practice and are **bannered as RECORD ONLY, not to be used or extended** (RULE 7 — retained,
not erased). **Nothing in the live engine imports any of it.**

⇒ Where an outside route happens to reach the same number, that is **agreement and nothing
more** — no words, no literals, no borrowed claims, and no result here depends on it.
