# ASSESSMENT -- rtl/scale_bridge_manip.sv  (NEW -- A DECLARED RULE 2 VIOLATION, QUARANTINED)
`120800Z NOV 26` - HAILO, under CO order 092255Z. CO's design, his words: *"It will set the
scale length of the group edge to a set physical value. I know this isn't a derived native
thing, but it is going to be accepted as a single choice for now... I want it to be able to set
this edge length based on the idea it takes 5 hops to cross the group. The default scale should
be the compton/5 because that would leave one edge to the other a full compton."*
Target `~/icosian-pf2`, branch `pf2/levels`. Host derivation: `pf/scale_bridge.py`, PASS 5.

## ⛔⛔⛔ CONTAMINATION FIRST, BECAUSE THAT IS WHAT THIS MODULE *IS*
`lambda_C = h/(m_e c)` **IS MASS-FOUNDED.** ENGINE RULE 2 forbids quantities founded on
mass-energy equivalence. **This module violates that rule KNOWINGLY, BY THE CO'S EXPLICIT
ORDER, as EXACTLY ONE INPUT AT EXACTLY ONE BOUNDARY.** The design is the quarantine:
⚑ **ONE CONSTANT.** A single mantissa + a single power-of-two exponent, **as literals in the
source** (M53: *"a constant is free ONLY as a literal in the source"*). **If it ever grows a
second constant, or a runtime-loaded coefficient, or a fitted term, the quarantine has failed
and that is the defect to report — not the LUT count.**
⚑ **ONE DIRECTION.** Native integer in, scaled readout out. **Nothing scaled is ever fed back
into the carrier.** A scaled value entering a tick would contaminate the engine itself.
⚑ **LABELLED AT EVERY PORT.** Every output carrying metres is named `*_scaled` so no downstream
reader can mistake it for native.
⛔ **AND IT CANNOT MAKE A PREDICTION.** A scaled readout is a UNIT CONVERSION of a native
number: it carries no new information and can neither confirm nor refute anything about the
framework. **CO said as much — "this isn't a derived native thing" — and this module must not
quietly upgrade it.** Any report of its output says SCALED.
⚠ **NO NAME STANDS FOR A PLACE:** the hop count is an input, not an index; there is no
length-per-shell table. The module holds **no** register of what the tick regenerates.

## CONTAMINATION: a declared Rule 2 violation, and the module's design IS the quarantine
⛔⛔⛔ **`lambda_C = h/(m_e c)` IS MASS-FOUNDED and ENGINE RULE 2 FORBIDS IT.** This module is a
**knowing, CO-ordered** violation held to **exactly one input at exactly one boundary.**
⚑ **ONE constant** — one mantissa, one power-of-two exponent, **literals in the module source**
(M53). No runtime load; no register holding anything the tick regenerates.
⚑ **ONE DIRECTION:** native integer in, **scaled** readout out. **Nothing scaled is ever fed
back into the carrier** — a scaled value entering a tick would contaminate the engine itself.
⚑ **LABELLED AT EVERY PORT:** every metre-valued output is named `*_scaled`, so no downstream
reader can mistake it for native.
⛔ **NO NAME STANDS FOR A PLACE:** the hop count is an **operand**, not an index. There is **no
length-per-shell table** and no phase->value map — the error that cost 92.9% of a chip.
⛔ **NO FITTED PARAMETER.** The mantissa is determined by the declared number and the chosen
width, and the generator **aborts** if the round trip drifts or if 5 hops misses `lambda_C`.
⛔ **AND IT CANNOT MAKE A PREDICTION.** A scaled readout is a **unit conversion** of a native
number: no new information, and it can neither confirm nor refute anything native. CO said it
plainly — *"this isn't a derived native thing"* — and this module must not quietly upgrade it.
⛔ **IF IT EVER GROWS A SECOND CONSTANT, a runtime coefficient, or a fitted term, THE
QUARANTINE HAS FAILED** — and that, not the LUT count, is the defect to report.

## NATIVITY: one multiply by a literal, and the readout is ONE RIGHT-SHIFT
⚑ The native state needs **no length at all** — the edge **is** the unit. So the datapath is:
```
  scaled_mantissa = native_hops * EDGE_MANT      ONE multiply by a SOURCE LITERAL
  scaled_exp      = EDGE_SEXP                    carried OUT, not applied
```
and the consumer does the single right-shift. **That is the corpus ALU node form exactly**
(*"eight integers plus one small integer s that records the running power-of-two scale"*,
readout *"one right-shift"*).
⚑ **THE `/5` DOES NOT EXIST IN THE DATAPATH.** Measured: `N(5) = 25`, not a power of four, so
a `/5` is **NOT HOSTED** and would import the exact disease `pf/scale.py` was built to find.
Because the edge is the unit, **the diameter is 5 edges and the Compton is 5 edges** — the 5
stays a **HOP COUNT in the graph, where it is measured**, and never becomes a divisor.
⛔ **0 DSP IS NOT THE TEST, AND NEITHER IS 0 CARRY8** — measured this watch, `zforce4`
SECTOR=3 reads 0 CARRY8 at LW=3 and **24 at LW=16, same RTL.** So **every carry figure for this
module carries its mantissa width**, and a bare "0 CARRY8" is not a result.
⚠ **DECLARED: a literal multiply is a real multiply.** The corpus ALU spec BUDGETS integer
multipliers (128 int-mult + 144 int-add per tick), so one literal multiply at readout is
within spec — **but it is one multiply and I will print its cost, not call it free.** I have
already claimed "the literal multiply is free/0 LUT" once and been wrong (that was multiply by
ZERO; the real cost was 484 LUT).

## NECESSITY: nothing in the repo holds a physical length
⛔ Re-derivation checks have fired **25** times, so explicitly: grepped `pf/` and `host/` for
`compton`/`scale_bridge`/`edge length` — **zero hits.** No module sets a physical scale; the
whole stack is dimensionless by construction, which is why this has to be a new, isolated top
rather than a change to an existing one.
⚑ `pf/shadow.py` already measures the antipodal distance and `pf/scale_bridge.py` re-derives
it here (shell census `{0:1,1:12,2:32,3:42,4:32,5:1}`, one node at 5, and it **is** `-v`), so
the premise is measured, not assumed.
⚠ **AND IT MUST NOT BE WIRED INTO `zpfphys`.** The native physics top stays dimensionless. This
is a **sibling** at the boundary, not a block inside the stack.

## LINEAR: no counter, no accumulation, no per-tick work
⚑ Combinational: hops in, scaled mantissa out. **Nothing per-tick, no state, no sequence.**
The hop count is a small integer input (0..5 covers the whole carrier, since the diameter is 5).
⚑ **The 5-hop path is an EXACT angular geodesic**, which is what makes the construction
well-posed: the NN dot is `4<p,q> = (0,2)` on all 12 neighbours ⇒ `cos = phi/2 = 36 deg`
exactly, and **5 x 36 = 180** exactly. If edges had differing angular length the whole "5 hops
= one crossing" idea would be ill-defined; measured, they do not.

## TAPPABILITY: both -debug modes, and every output ported
⚑ Mantissa, exponent, and the hop-scaled result are all top-level ports, so nothing is
prunable. ⚠ **MEASURED THIS WATCH: top-level PORTS are sufficient readers** — `zpfphys` with
its observation fold switched off keeps all nine blocks. **So no liveness fold is added here;
adding one would be 445 LUT of the mistake I just retracted.**
⛔⛔ `-debug off` and `-debug typical` have returned **opposite verdicts on identical RTL** in
this repo. **Both run; both must print the same token.**
⚑ **`-flatten_hierarchy none` is a REPORTING CONTROL** for attributing cost, not a fix — that
confusion is what made me misdiagnose a prune that never happened.

## THE CONTROLS THAT MUST FIRE
1. **HOP IDENTITY:** 5 hops must give **exactly** the declared Compton mantissa, bit for bit —
   that is the single claim of the module.
2. **ZERO HOPS:** must give exactly zero.
3. **PLANTED CONSTANT:** a wrong mantissa literal must **FAIL** the 5-hop gate.
4. **NO FEEDBACK PATH:** a text check that no `*_scaled` signal is read by anything but a
   top-level port — the quarantine as a gate, not a promise.
⛔ **EXACT COUNTS AND BIT-EXACT COMPARES, `===`, NEVER INEQUALITIES.** No tolerance: the
mantissa is an integer and the comparison is integral.
⛔ **GATES WRITTEN AFTER THE TRAJECTORY IS MEASURED.**

## NOT
⛔ **NO SILICON.** OOC synthesis + `xsim` only. Nothing programmed, `ring216_inj` untouched.
⛔ **NO PREDICTION. NO ORBIT. NO MAGNETISM. NO CHARGE VALUE.**
⛔ **AND NO SECOND SCALAR.** One choice, one boundary. The moment there are two, this file's
NECESSITY answer is void and the module should be reconsidered, not extended.
