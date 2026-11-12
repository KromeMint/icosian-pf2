# ASSESSMENT -- rtl/gen_scale_bridge_manip.py  (NEW)
`120800Z NOV 26` - HAILO, under CO order 092255Z. Companion to
`.claude/assess/scale_bridge_manip.sv.md`, which carries the full argument. Emits the module
and its TB. Host derivation: `pf/scale_bridge.py`, PASS 5 · FAIL 0.

## ⛔⛔⛔ CONTAMINATION FIRST -- IT IS THE POINT OF THE FILE
`lambda_C = h/(m_e c)` is **MASS-FOUNDED** and ENGINE RULE 2 forbids it. **This generator
emits a KNOWING, CO-ORDERED violation as ONE INPUT AT ONE BOUNDARY**, and the generator is
where the quarantine is enforced:
⚑ It emits **ONE** mantissa and **ONE** power-of-two exponent, **as literals in the module
source** (M53). ⛔ **If this file is ever edited to emit a second constant, a runtime-loaded
coefficient, or a fitted term, THE QUARANTINE HAS FAILED** and that is the defect to report.
⚑ It **ABORTS** if the emitted mantissa does not reproduce `lambda_C` to the full precision the
chosen width allows -- so the one declared number cannot silently drift.
⚑ Every metre-valued port it emits is named `*_scaled`, so no reader can mistake it for native.
⛔ **It emits NOTHING that feeds back into the carrier.** A scaled value entering a tick would
contaminate the engine itself; the emitted module is one-directional by construction.
⚠ **DECLARED: HOST build code.** Only the two literals and the datapath it prints reach
hardware.

## NATIVITY: it emits one literal multiply and carries the exponent OUT
```
  scaled_mant = hops * EDGE_MANT     ONE multiply by a SOURCE LITERAL
  scaled_exp  = EDGE_SEXP            carried OUT, never applied
```
The consumer performs the single right-shift -- the corpus ALU readout form.
⚑ **NO `/5` IS EMITTED.** `N(5) = 25`, not a power of four, so `/5` is **NOT HOSTED**. Because
the edge **is** the unit, the diameter is 5 edges and the Compton is 5 edges: the 5 stays a
**HOP COUNT in the graph where it is measured.** The generator must never print a division.
⛔ **0 DSP IS NOT THE TEST AND NEITHER IS 0 CARRY8** -- measured this watch, `zforce4`
SECTOR=3 gives 0 CARRY8 at LW=3 and **24 at LW=16, same RTL.** So the generator prints the
**mantissa width alongside every carry figure.**
⚠ **A literal multiply is a REAL multiply.** The ALU spec budgets 128 int-mult/tick so one at
readout is in spec, but **I will print its cost and not call it free** -- I claimed "the
literal multiply is free/0 LUT" once and was wrong (that was multiply by ZERO; real cost 484
LUT).

## NECESSITY: nothing in the repo holds a physical length
⛔ Re-derivation checks have fired **25** times. Grepped `pf/` and `host/` for
`compton`/`scale_bridge`/`edge length`: **zero hits.** The stack is dimensionless by
construction, so this must be a new isolated top, not a change to an existing one.
⚑ The premise is **measured, not assumed**: shell census `{0:1,1:12,2:32,3:42,4:32,5:1}`, one
node at distance 5, and it **is** `-v`; NN dot `4<p,q> = (0,2)` on all 12 ⇒ `36 deg` exactly;
**5 x 36 = 180** exactly, so the 5-hop path IS the half great circle.
⚠ **MUST NOT BE WIRED INTO `zpfphys`** -- the native physics top stays dimensionless. Sibling
at the boundary, never a block inside the stack.

## CONTAMINATION: a declared Rule 2 violation, and the generator is the quarantine
⛔⛔⛔ **`lambda_C = h/(m_e c)` IS MASS-FOUNDED and ENGINE RULE 2 FORBIDS IT.** This file emits
a **knowing, CO-ordered** violation as **exactly one input at exactly one boundary.** The
generator is where that is enforced, not promised:
⚑ **ONE constant** — one mantissa, one power-of-two exponent, **as literals in the module
source** (M53: *"a constant is free ONLY as a literal in the source"*). No runtime load, no
register holding what the tick regenerates.
⚑ **It ABORTS** if the emitted mantissa fails to reproduce `lambda_C/5` to the width's
precision, and **aborts again** if 5 hops does not land on `lambda_C` — so the one declared
number cannot silently drift.
⚑ **It ABORTS if the emitted RTL contains a division.** `N(5) = 25` is not a power of four, so
`/5` is **NOT HOSTED**; the 5 must stay a **hop count in the graph**, where it is measured.
⚑ **ONE DIRECTION, labelled:** every metre-valued port is named `*_scaled`, and **nothing
scaled is ever fed back into the carrier** — a scaled value entering a tick would contaminate
the engine itself.
⛔ **NO NAME STANDS FOR A PLACE:** the hop count is an **operand**, not an index; there is no
length-per-shell table and no phase->value map.
⛔ **IF THIS FILE IS EVER EDITED TO EMIT A SECOND CONSTANT, A RUNTIME-LOADED COEFFICIENT, OR A
FITTED TERM, THE QUARANTINE HAS FAILED** — and that, not the LUT count, is the defect to report.
⛔ **AND IT EMITS NO PREDICTION.** A scaled readout is a unit conversion of a native number: it
carries no new information and can neither confirm nor refute anything native. CO said it
plainly — *"this isn't a derived native thing"* — and this generator must not upgrade it.

## LINEAR: combinational, no state, no sequence
⚑ Hops in, scaled mantissa out. Nothing per-tick. Hop count is a small integer (0..5 spans the
carrier, since the diameter is 5). **No index, no length-per-shell table** -- the hop count is
an operand, not an address.

## TAPPABILITY: ports only, and NO liveness fold
⚑ Mantissa, exponent and result are all top-level ports, so nothing is prunable.
⚠ **MEASURED THIS WATCH: top-level ports ARE sufficient readers** -- `zpfphys` with its
observation fold off keeps all nine blocks at 607 LUT. **So this generator emits NO liveness
fold; emitting one would repeat 445 LUT of the mistake I just retracted.**
⛔⛔ Emits a TB that runs under **both** `-debug off` and `-debug typical`, which have given
**opposite verdicts on identical RTL** here; both must print the same token.
⚑ `-flatten_hierarchy none` is a **reporting control**, not a fix.

## THE CONTROLS THAT MUST FIRE
1. **BUILD-TIME ROUND TRIP:** the emitted mantissa, read back at the emitted exponent, must
   reproduce `lambda_C/5` to the width's precision, or **ABORT**.
2. **HOP IDENTITY:** 5 hops must give **exactly** the Compton mantissa, bit for bit.
3. **ZERO HOPS:** exactly zero.
4. **PLANTED CONSTANT:** a wrong mantissa must **FAIL** the 5-hop gate.
⛔ **`===` AND EXACT INTEGER COMPARES, NEVER INEQUALITIES.** The mantissa is an integer; no
tolerance exists in the TB.
⛔ Pass tokens are literal `$display`, never a ternary over strings (that printed
`6504960788430672723`); every gate `$fatal`s.

## NOT
⛔ **NO SILICON.** Emits RTL + TB; OOC synthesis for cost, `xsim` for correctness.
⛔ **NO PREDICTION** -- a scaled readout is a unit conversion and carries no new information.
⛔ **NO ORBIT. NO MAGNETISM. NO CHARGE VALUE. NO SECOND SCALAR.**
