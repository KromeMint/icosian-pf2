# ASSESSMENT -- rtl/tb_zrns9.sv  (NEW, generated)
`120302Z NOV 26` - HAILO, under CO order 092255Z. Testbench for `zrns9`; see
`.claude/assess/zrns9.sv.md` for the module's full argument. Emitted by `rtl/gen_zrns9.py`,
never hand-edited.

## WHAT IT GATES
The residue solve is **exact**, so the gate is **exact**: all nine CRT-reconstructed numerators
compared with `===` against the rational solve's `[14804,-1196,-736,2309,-1091,64,511,-889,-420]`.
**No inequality anywhere** — an approximate gate would misstate what was achieved. `zrelax9`'s
bench had to accept a step-quantum floor; this one must not, and the difference is the point.

## NATIVITY: a testbench; it claims nothing about arithmetic
⚠ **DECLARED: this is a TESTBENCH.** Not synthesised, no datapath, so the adds-and-shifts
question does not apply to it. What it *asserts* about nativity is checkable: that the module
reproduces the exact rational with **5-bit lanes and no inter-lane carry**.

## NECESSITY: no existing bench tests a residue representation
⛔ `tb_zresolv9.sv` gates the one-shot inverse by an exact integer residual; `tb_zrelax9.sv`
gates an iteration against a step-quantum floor. Both are **retained** as the baselines.
Neither tests residues, lane coprimality, or CRT. This is new.

## LINEAR: it drives one source and reads one pass
⚑ No clock-stepped iteration to manage — the solve is combinational. **No index, no table, no
address.** It reads ports; it does not reach inside.

## CONTAMINATION: only the nine source values and the lane moduli enter
⚑ No SM token, no mass, no charge, no fitted constant, no mass-energy equivalence. Two sources
are driven: a **zero vector** and R40's **mean-free defect source** (`119, -1 x8`, with
`sum size.s = 0` exactly) — both structural, neither tuned.
⚠ The expected numerators appear in the bench as the comparison target. **They are derived by
the generator from the carrier and asserted there**, not typed by me — but they ARE a stored
vector, which is why the module *also* exports the raw residues so the lane arithmetic can be
checked independently of the reconstruction.

## TAPPABILITY: it exists to make the residues observable
⚑ Reads all four lanes' nine residues plus the reconstruction. A residue vector is a complete
representation, so nothing is hidden by tapping it. `-debug off` vs `-debug typical` have
returned **opposite verdicts on identical RTL** in this repo — **both are run, both must
agree**, and on `zrelax9` they agreed on a *failure* twice, which is how I knew it was real.

## THE CONTROLS, ALL OF WHICH MUST FIRE
1. **PLANTED COEFFICIENT:** one entry of a lane's inverse off by one **must** change the
   reconstruction.
2. **BAD LANE:** a modulus sharing a factor with `D = 12600` (7 is used) **must FAIL** to
   reproduce the answer. This is what *justifies* the coprimality condition instead of
   assuming it — without it, "choose lanes coprime to D" is an unargued rule.
3. **ZERO SOURCE:** must give zero in every lane and must **not** match the defect answer.
⛔ All structural comparisons use `===`. Exactness is the claim, so exactness is the gate.

## NOT
⛔ **NO SILICON.** Simulation only. Nothing programmed, `ring216_inj` not restarted.
