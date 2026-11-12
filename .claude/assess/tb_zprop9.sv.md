# ASSESSMENT -- rtl/tb_zprop9.sv  (NEW, generated)
`120500Z NOV 26` - HAILO, under CO order 092255Z. Testbench for `zprop9`; see
`.claude/assess/zprop9.sv.md` for the module's full argument. Emitted by `rtl/gen_zprop9.py`.

## WHAT IT GATES, AND THE ONE GATE THAT IS NEW
The rate. The corpus states *"φ/2 relaxation rate"*, and the host measured the plain fixed
point decaying at **0.809016982 vs φ/2 = 0.809016994**. So the bench measures the **ratio of
successive per-tick deltas** and requires it to approach φ/2. **A machine that converges at
the wrong rate is not this machine** — and no earlier bench in this repo tested a *rate*,
only a residual.

## NATIVITY: a testbench; it claims nothing about arithmetic
⚠ **DECLARED: this is a TESTBENCH.** Not synthesised, no datapath; the adds-and-shifts
question does not apply. It uses wide integers for ratio arithmetic because a witness is not a
datapath, and **nothing it computes enters hardware.**

## NECESSITY: no existing bench measures a convergence RATE
⛔ `tb_zresolv9.sv` gates an exact integer residual; `tb_zrelax9.sv` gates an iteration against
a step-quantum floor; `tb_zrns9` (if built) would gate exact CRT. **None measures a rate.**
All are **retained** (RULE 7) as the comparison baselines.

## LINEAR: drives ticks and reads deltas
⚑ A clock, a reset, a source, a tick count. **No index, no table, no address.** It reads
ports; it does not reach inside.

## CONTAMINATION: only the source and the structural constants enter
⚑ No SM token, no mass, no charge, no fitted constant, no mass-energy equivalence. Two sources:
a **zero vector** and R40's **mean-free defect source** `(119, −1×8)` with
`Σ size_j·s_j = 0` exactly — both structural, neither tuned.
⚠ φ/2 is **not a tuned threshold**: it is the corpus's stated rate, and the gate's tolerance is
declared as a convergence band, not a structural equality.

## TAPPABILITY: it exists to make the rate observable
⚑ Reads the exported state and per-tick delta — the delta ratio is the **only** on-chip
evidence the machine relaxes at the specified rate. `-debug off` vs `-debug typical` have
returned **opposite verdicts on identical RTL** in this repo; **both are run, both must agree**
(on `zrelax9` they agreed on a *failure* twice, which is how I knew it was real).

## THE CONTROLS, ALL OF WHICH MUST FIRE
1. **RATE:** the measured delta ratio must approach **φ/2**; a wrong rate fails.
2. **MEAN-FREE:** a non-mean-free source must be rejected before solving — a raw unit source
   drifted along the kernel in both `-debug` modes once already.
3. **PLANTED COEFFICIENT:** `zprop9_bad` must reach a different fixed point.
4. **ZERO SOURCE:** must stay at zero and must not match the defect answer.
⛔ Structural comparisons with `===`; the rate is a measured ratio, declared as such.

## NOT
⛔ **NO SILICON.** Simulation only. Nothing programmed, `ring216_inj` not restarted.
