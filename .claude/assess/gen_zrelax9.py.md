# ASSESSMENT -- rtl/gen_zrelax9.py  (NEW)
`120230Z NOV 26` - HAILO, under CO order 092255Z. Companion to
`.claude/assess/zrelax9.sv.md`, which carries the full argument for the module this emits.
CO `120230Z`: *"lets take our current version, full manip stack, into rtl and see what she do"*
— the engine RTL is reopened by him. Target: `~/icosian-pf2`, branch `pf2/levels`.

## WHY A GENERATOR
The operator `A = 120I - 120.Pbar + 120.Pi` is **derived from the carrier**, not chosen. Typed
by hand its 81 entries become an unaudited tabulated input — the defect still open against the
four `rho_hat` coefficients. This derives them from `pf.field.Carrier9` at build time and
**asserts every one is an exact integer, aborting rather than rounding**, then prints them as
source literals so each constant's provenance is one `git grep` away.

## NATIVITY: build-time exact rationals; the emitted datapath is adds and shifts only
⚑ Works in `fractions.Fraction` throughout and **asserts integrality** of every emitted
  coefficient. The assert is the only thing between a float and a literal.
⚑ What it emits: entries from `[-108 .. 132]` — **8 bits signed**, against `zresolv9`'s 15 —
  and an iteration `x <- x + ((b - A.x) >> k)` that is **integer adds, multiplies by small
  literals, and one right shift. No divider. No non-power-of-two scale.** `120 = (x<<7)-(x<<3)`.
⚑ The emitted state is the corpus's node form exactly: **integers plus one power-of-two
  scale**, the fractional point a shift at readout.
⛔ **0 DSP IS NOT THE TEST.** Carries are expected and **budgeted** (the ALU spec spends 144
  integer adds per tick). The claim is narrower: **no divider, no non-power-of-two scale,
  literals an order of magnitude smaller than the module this replaces.**
⚠ **DECLARED: this is HOST build code.** The adds-and-shifts question does not apply to the
  generator and I am not claiming it does. Nothing it computes at runtime enters hardware —
  only the literals it prints.

## NECESSITY: checked first, and what is replaced is named not deleted
⛔ Re-derivation checks have fired **22 times**. Checked: nothing in `rtl/` iterates the
  nine-class operator (`grep -rliE "richardson|relax" rtl/` is empty); no generator emits it.
  `rtl/zresolv9.sv` solves the same equation by the **opposite** method and is **RETAINED as
  the measured baseline** (RULE 7) — direct-vs-iterative is the comparison being made.
⚑ `pf/resolvent.py` and `pf/field.py` remain the exact-arithmetic witnesses and are untouched.

## LINEAR: emits one iteration per cycle, no index
⚑ One small integer matvec **reused** per cycle, not 81 wide products at once. **No
  `TABLE[state]`, no runtime subscript** — coefficients become wiring. A counter exists only
  as an iteration budget and addresses nothing.
⚠ Latency is reported as an **iteration count**, never a time. Ticks/sec is not measured.

## CONTAMINATION: only the nine source values enter
⚑ No SM token, no mass, no charge, no fitted coefficient, no float in the emitted datapath, no
  mass-energy equivalence (RULES 2, 3). `A` comes from the carrier's own conjugacy classes and
  the 12-element transport set. The shift `k` is a **parameter measured by the convergence
  gate**, with its upper bound fixed by the divergence control — not a tuned constant.
⚠ **DECLARED:** comparison numbers are our own prior OOC runs on this same part. No spec
  sheet, no vendor claim, no timed interpreter.

## TAPPABILITY: the residual is exported, because it is the only convergence witness
⚑ Emits the residual `b - A.x`, the iteration count and a `converged` flag as **ports**. An
  unobserved output is a removable output, and `-debug off` vs `-debug typical` have already
  given **opposite verdicts on identical RTL** here. **Both modes are run; both must agree.**
⚑ Emits a **planted-fault twin** whose fixed point must differ, and the TB fails if the plant
  does not fire. It also emits the **divergence control** — a step too large must blow up, or
  convergence carries no information.
⚑ The convergence gate checks `max|b - A.x|` against **the operator**, not a stored vector, so
  it cannot be satisfied by memorisation. Structural comparisons use `===`, never inequalities.

## NOT
⛔ **NO SILICON.** Emits RTL + TB only; OOC synthesis for a cost number, `xsim` for
  correctness. Nothing programmed, `ring216_inj` not restarted.
⛔ **STATICS only** — the tick does not preserve class functions (118/120). No dynamics claim.
