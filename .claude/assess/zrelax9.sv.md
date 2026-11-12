# ASSESSMENT -- rtl/zrelax9.sv  (NEW)
`120230Z NOV 26` - HAILO, under CO order 092255Z. CO `120230Z`: *"lets take our current
version, full manip stack, into rtl and see what she do"* — the engine RTL is reopened by him,
which the bell said was his call to make.
Target repo: `~/icosian-pf2`, branch `pf2/levels`.

## WHAT THIS REPLACES AND WHY
`rtl/zresolv9.sv` solved F11's nine-class field equation as **one combinational 9x9 matvec with
15-bit literals on 44-bit words**, and measured **12,736 LUT / 2,523 CARRY8**. The CO's read:
*"carry 8 means you are doing math outside of our native structure."* The diagnosis, measured:
`D = 12600 = 2^3.3^2.5^2.7` is not a group element, not a `Z[phi]` unit, and not a power of
two, so none of the three native mechanisms applied and it fell to binary carry chains.
⇒ His two hints closed it. **`4<p,q>` is integer in `Z[phi]` on all 14,400 pairs — the carrier
IS pure-shift at `^4`.** And `phi^2 = phi+1` handles every power of phi, but **units are
`+-phi^n` with norm `+-1`, so `m = 2^k . unit` needs `N(m) = +-4^k`; N(3)=9, N(5)=25, N(7)=49,
NONE** — a proof that no reformulation in the carrier's field makes /3, /5, /7 a shift.
⇒ **Therefore the 3/5/7 were never in the geometry. They came from AVERAGING by the valence
12 = 4.3 and from the RECIPROCALS `tau = 1/(1-mu)`.** Both are my choices, not carrier
operations. This module stops doing either.

## NATIVITY: integer adds and power-of-two shifts, and nothing else
⚑ **MEASURED before writing a line:** `A = 120I - 120.Pbar + 120.Pi` is **entirely integer**,
  entries drawn from `[-108, -30, -20, -18, -9, -8, 0, 1, 2, 12, 20, 30, 82, 110, 121, 132]`
  — **8 bits signed**, against `zresolv9`'s 15. And `120 = (x<<7) - (x<<3)`: multiplying the
  source by 120 is **two shifts and a subtract**.
⚑ The iteration is `x <- x + ((b - A.x) >> k)`. **Every operation is an integer add, an
  integer multiply by a small literal, or a right shift. There is no divider and no
  non-power-of-two scale anywhere in the datapath.**
⚑ **The state is exactly the corpus's node form** — integers plus one power-of-two scale,
  with the fractional point a shift at readout. That is not an analogy; `F` fractional bits IS
  the `2^-s` the ALU spec describes.
⛔ **0 DSP IS NOT THE TEST.** Carries are **expected and budgeted** here — the corpus's own
  ALU spends 144 integer adds per tick. What I claim is narrower and checkable: **no divider,
  no non-power-of-two scale, and literals an order of magnitude smaller than `zresolv9`'s.**
⚠ **DECLARED, and it is the real cost:** Richardson converges **toward** the answer and never
  lands on the exact rational `14909/12600`. So this trades **exact-but-needs-a-divider** for
  **shift-only-but-approximate-to-N-bits**. In fixed-width hardware the exact rational was
  never deliverable anyway — which means `zresolv9` spent 2,523 carry chains protecting an
  exactness silicon cannot hold. **The accuracy-vs-width curve is MEASURED here, not assumed.**

## NECESSITY: relooked first, and the thing being replaced is named
⛔ Re-derivation checks have fired **22 times** this stretch. Checked before writing:
  `command grep -rliE "richardson|relax" rtl/` returns nothing; no module iterates the
  nine-class operator. `rtl/zresolv9.sv` solves the same equation by the **opposite** method
  (one-shot inverse) and is **RETAINED, not deleted** (RULE 7) — it is the measured baseline
  this is compared against, and a direct-vs-iterative comparison is the point.
⚑ `host/` has no shift-only relaxation either; `pf/resolvent.py` and `pf/field.py` are the
  exact-arithmetic witnesses and stay that way. **This is the first iterative solver anywhere
  in the stack.**

## LINEAR: one iteration per cycle, and that is the architectural win
⚑ `zresolv9` was **fully combinational** — all 81 wide products at once, 27 logic levels. This
  is **one small integer matvec reused per cycle**, so the datapath is sized by ONE pass, not
  by the whole solve. That is the holonomic reading: the operator is resident, the state
  circulates through it.
⚑ **NO INDEX.** The coefficients are wiring; there is no `TABLE[state]`, no runtime subscript,
  nothing selects a coefficient at run time. A counter exists only as an iteration **budget**
  and addresses nothing. `pf/sweep_vonneumann.py` will sweep this file like the others.
⚠ Latency is iterations x 1 cycle and is **reported as a count**, never as a time.
  **Ticks/sec is not measured and will not be.**

## CONTAMINATION: nothing enters but the nine source values
⚑ No SM token, no mass, no charge, no fitted coefficient, no float literal, **no mass-energy
  equivalence** (RULES 2, 3). `A` is built from the carrier's own conjugacy classes and the
  12-element transport set — content, not labels. The step `k` is a **shift amount**, declared
  as a parameter, not a tuned constant: the convergence gate measures it rather than trusting
  it, and the divergence control fixes its upper bound.
⚠ **DECLARED:** comparison figures come from **our own prior OOC runs on this same part**
  (`zresolv9` 12,736 LUT / 2,523 CARRY8; `ztick8` 57 LUT / CARRY8 0). No spec sheet, no vendor
  claim, no timed interpreter.

## TAPPABILITY: the residual is a port, because it is the convergence witness
⚑ The residual `r = b - A.x` is **exported**, not buried: it is the only on-chip evidence that
  the iteration is converging, and an unobserved output is a removable output. Same for the
  iteration count and a `converged` flag.
⚑ CO `092255Z`: *"no need to prune a signal that can be used later and is cheap."* Here it is a
  **correctness** property: `-debug off` and `-debug typical` have already returned **opposite
  verdicts on identical RTL** in this repo when a signal had no reader. **BOTH MODES ARE RUN
  AND BOTH MUST AGREE.**

## THE CONTROLS THAT MUST FIRE
1. **Divergence control:** `k` too small (step too large) **must blow up** — measured in host
   as 7.7e+111 at `k=1`. If every `k` converged, convergence would carry no information.
2. **Planted coefficient fault:** one entry of `A` off by one must move the fixed point.
3. **The residual is the gate, not a stored answer:** convergence is declared by
   `max|b - A.x|` falling below a threshold computed from the word width, so it checks against
   **the operator**, not a memorised vector. A lookup cannot satisfy it.
4. **Exact counts on structure** — iteration counts and widths are compared with `===`, never
   with an inequality on a structural quantity.

## WHAT THIS IS NOT
⛔ **NO SILICON.** No bitstream, no PAR, nothing programmed, `ring216_inj` not restarted. OOC
  synthesis for LUT/FF/DSP/BRAM/CARRY8 and `xsim` for correctness. That is all.
⛔ **STATICS.** The tick does not preserve class functions (118/120) — it preserves the nine
  isotypic blocks. No dynamics claim is made from this module.
