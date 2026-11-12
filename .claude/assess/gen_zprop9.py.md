# ASSESSMENT -- rtl/gen_zprop9.py  (NEW)
`120500Z NOV 26` - HAILO, under CO order 092255Z. Companion to `.claude/assess/zprop9.sv.md`,
which carries the full argument. CO `120530Z`: *"the build and cost it"*.

## WHY A GENERATOR
The incidence `12·Pbar` and the class sizes are **derived from the carrier**, not chosen. Typed
by hand they are an unaudited table. This derives them from `pf.field.Carrier9`, **asserts**
every row sums to exactly 12 (the 12-way fan-in) and every entry is an integer, and **aborts
rather than round**.

## NATIVITY: emits adds, shifts and relabels; the one division is declared
⚑ Emits the incidence with entries `{0,1,2,3,4,5,12}`, **CSD ≤ 2 each**, rows summing to 12.
⚑ **No step size, no ω, no convergence detector** — the rate is φ/2, from the corpus, verified
at 0.809016982 vs 0.809016994.
⛔⛔ **DECLARED, NOT HIDDEN:** `Pbar` is an average and carries `1/12`. I proved earlier that
**12 is not a power of two times a ℤ[φ] unit** (`N(12) = 144`, not a power of 4), so the rate
being φ/2 does **not** make this divider-free. The generator emits `/12` as
`(>>2)` followed by the **truncated binary series for 1/3** (`0.01010101…`) — shifts and adds,
no divider primitive, at a real cost of roughly `FW/2` adds. **That cost is measured, not
waved through.**
⚠ **DECLARED: HOST build code.** The adds-and-shifts question does not apply to the generator;
only the literals it prints enter hardware.

## NECESSITY: nothing in rtl/ is a parameter-free φ/2 fixed point
⛔ Re-derivation checks have fired 23 times. `zresolv9`, `zrelax9`, `zrns9` are **RETAINED**
(RULE 7) — the four-way comparison is the result. This removes two *parameters*, not the
operator, and that distinction is stated in the emitted header.

## LINEAR: one tick per cycle, which is axiom A2b, not a scheduling choice
⚑ A2b: the transfer is **non-simultaneous, one hop per tick**, causal depth = diameter 5.
Emits one simultaneous class update per cycle. **No index**, no `TABLE[state]`, no runtime
subscript; a tick counter is a budget and addresses nothing.
⛔ **CONSTRAINED BY A MEASURED NEGATIVE:** an in-place sweep in causal hop order does **NOT**
converge — tested at 2⁻³/2⁻⁴/2⁻⁵ on the nine classes **and** on all 120 nodes, failing
identically to index order. So the emitted update is **simultaneous per tick**. The front is
real in the geometry but does not license Gauss-Seidel, and none is emitted.

## CONTAMINATION: only the nine source values enter
⚑ No SM token, no mass, no charge, no fitted constant, no float in the emitted datapath, no
mass-energy equivalence (RULES 2, 3). Operator from the carrier's own classes and the
12-element transport set.
⚠ The source must be **mean-free** (without Π the operator is singular on the constant mode).
The TB drives R40's defect source `(119, −1×8)`, `Σ size_j·s_j = 0` exactly, and **gates it**.
⚠ Comparison figures are our own prior OOC runs on this part.

## TAPPABILITY: the per-tick delta ratio is the only rate witness
⚑ Emits the state and the per-tick change as **ports**; the ratio of successive deltas is the
on-chip evidence that the machine relaxes at φ/2. Emits a **planted-fault twin**. Runs under
**both** `-debug` modes, which have disagreed on identical RTL here.

## NOT
⛔ **NO SILICON.** Emits RTL + TB; OOC synthesis for the cost, `xsim` for correctness.
⛔ **STATICS only.** Does not implement per-node firing on the 120 — not built, not claimed.
