# M107 — "UNIT GAIN" IS WRONG BY UP TO 264×

`092001Z NOV 26` · follows M106 `8cbd4de` · host measurement, zero control exact

---

## ⛔⛔⛔ THE CLAIM I HAVE REPEATED SINCE M74 IS WRONG

Every `STATE.md` revision and five milestone files carry the line *"input ephemeris error
NOT MEASURED and adds at unit gain."* The second half was never measured — it was an
assumption I kept restating until it read like a result.

**Measured**: perturb `r₀` or `v₀`, propagate the same arc, read `Δ(residual)/Δ(input)`.

| body | perturbation | residual (km) | Δ residual | **gain** |
|---|---|---|---|---|
| Mars | none | 205,304.4 | — | — |
| | `r₀ +1 km radial` | 205,276.0 | −28.5 | **28.48** |
| | `r₀ +100 km radial` | 202,456.3 | −2,848.1 | **28.48** |
| | `r₀ +1 km along-track` | 205,305.0 | +0.6 | 0.58 |
| | `v₀ +1 mm/s along-track` | 205,007.4 | −297.0 | 2.35 |
| EMB | none | 73,163.4 | — | — |
| | `r₀ +1 km radial` | 73,239.2 | +75.8 | **75.82** |
| | `r₀ +100 km radial` | 80,746.3 | +7,582.9 | **75.83** |
| | `r₀ +1 km along-track` | 73,164.0 | +0.6 | 0.63 |
| **Mercury** | none | 33,304.2 | — | — |
| | `r₀ +1 km radial` | 33,040.6 | −263.5 | **263.55** |
| | `r₀ +100 km radial` | 7,551.6 | −25,752.6 | **257.53** |
| | `r₀ +1 km along-track` | 33,307.3 | +3.1 | 3.15 |

**The gain is 28× / 76× / 264× for a RADIAL input error, and it is LINEAR across two
decades of magnitude** (28.48 at both 1 km and 100 km; 263.55 → 257.53 for Mercury). Not a
nonlinearity — a genuine amplification.

⚑ **The mechanism was stated BEFORE the run, which is what makes it evidence rather than a
story told afterwards:** a radial error changes `a`, which changes the period, which
produces an along-track drift growing **linearly in time**. That is exactly why an
along-track *position* error barely amplifies (0.58–3.15) while a radial one amplifies by
hundreds. The asymmetry is the signature.

**Zero control: a zero perturbation changes the residual by `0.000e+00` km — exact.**

---

## ⚑ WHAT THIS MEANS FOR THE 2–9× GAP — AND IT IS REASSURING, BUT ONLY BECAUSE IT WAS MEASURED

Inverting the gain against config H's residuals gives the input error that would account
for **all** of the observed miss:

```
Mercury   5,302 km / 263.55  =    20.1 km of input radial error
EMB      12,858 km /  75.82  =   169.6 km
Mars     38,475 km /  28.48  = 1,350.9 km
Venus     5,338 km            GAIN NOT MEASURED for this body
```

DE441's formal position uncertainties for the inner planets are orders of magnitude below
20 km. ⇒ **The input is NOT the dominant term, and the residual really is the method** —
first-order truncation plus the 15-vs-400 step resolution, as M98 and M106 said. But that
conclusion required the gain; without it the budget could not be closed in either
direction.

⛔ **And the gain figure now has to be carried wherever the residual is quoted.** A 20 km
input error at Mercury is indistinguishable from the entire method error. Anyone improving
the method below ~5,000 km at Mercury must bound the input to better than 20 km first, or
they will be optimising against noise.

---

## ⛔ LIMITS OF THIS MEASUREMENT, STATED

- **Measured on the BARE KEPLER arc**, not the corrected one. The corrected arc's gain
  could differ and is **NOT MEASURED**.
- **Venus's gain is NOT MEASURED** — only Mars, EMB, Mercury.
- Only radial and along-track directions; **cross-track NOT MEASURED**.
- The **printed precision** of the input *is* measured and is negligible: coordinates read
  as `-1.974852868472516E+08` km — 16 significant digits, so text quantisation is **~1e-7
  km = 0.1 mm**. ⇒ The file is not the limit.
- ⛔ **DE441's own uncertainty versus REALITY cannot be measured from DE441.** It remains
  **NOT MEASURED** and no amount of self-consistency testing will change that. What is now
  measured is the **gain** — how badly whatever error exists gets amplified.
- `hz.py` carries a duplicated `_host_root()` block appended after its `__main__` guard —
  dead code, noted, not touched this watch.

---

## ⛔ STILL OPEN

- The variational form is **not in RTL**; only the inverse power of the radius is. RHS
  assembly, the `û(û·dr)` product and the ABM state are all host-side.
- The ABM integrator needs **8×6 words of past-force state the RTL does not carry** — the
  largest unbuilt piece.
- Native build still **2–9× worse than the fine float baseline** on 7 of 8 body-epochs.
- GR not carried (~480 km of Mercury's). `zshadow` inert. Ten arrangements and C/P/T
  unbuilt. Corpus thermodynamics unread.
- **NO PAR, NO BITSTREAM, NO SILICON.**
