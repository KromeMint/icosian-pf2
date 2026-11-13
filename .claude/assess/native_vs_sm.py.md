# ASSESSMENT -- host/native_vs_sm.py  (NEW)
`130650Z NOV 26` - HAILO, under CO order 092255Z. CO's instruction, verbatim:
*"lets see some predictions out of our current full physics map... keep the native framework
predictions being created using the frameworks physics field theories, concepts and principles.
Do not try to make the framework solve SM equations, do the SM equations separately and in
their own way and compare the two different outcomes. It helps us"*

## WHAT THIS IS, AND WHY IT IS NOT `predictive_bench.py` AGAIN
`host/predictive_bench.py` (11/11 gates) compares **framework values to MEASURED values**. That
is one column against reality. **CO is asking for TWO COLUMNS: the framework computing its own
way, the SM computing its own way, and the OUTCOMES compared.**
⇒ **The informative axis is NOT numerical accuracy. It is WHICH SIDE DERIVES A QUANTITY AND
WHICH SIDE ASSIGNS IT.** `N_c = 3` is an INPUT to the SM and a THEOREM on the carrier (the
ramified prime of `Q(sqrt-3)`); hypercharges are ASSIGNED to cancel anomalies in the SM and fall
out of `order | 30` here. Conversely `sin^2 theta_W` is COMPUTED by the SM from running and
read **121.20 sigma** wrong here. **A ledger of derived-vs-assigned says something an accuracy
table cannot.**
⛔ Re-derivation checked FIRST, via `.claude/claims-index.py`: every `*vs*` file in the repo
(`tg_vs_modern`, `tg_force_vs_standard`, `sp_ordering_vs_eccentricity`, `tg_pair_vs_physical`,
`horizons/test_vs_horizons`) is **ORBITAL and stood down 111108Z**. Nothing covers the live
sectors as two independent columns. **This is new.**

## NATIVITY: the native column touches nothing but the carrier
⚑ Every native value is computed from the carrier and the corpus alone: `phi`, the 120 nodes,
the nine classes and their characters, `order | 30`, the ramified prime `(1-omega)`,
`delta = 2/9`, the counts (119, 120, 30, 24). **No SM quantity enters a native derivation.**
⚑ Exact in `Q(phi)`/`Q` wherever the native route is exact; floats appear only as the readout
for comparison, which is the file's purpose.
⛔ **THE SM COLUMN IS COMPUTED SEPARATELY AND IS ALLOWED TO USE SM INPUTS** -- that is the
instruction. It is clearly fenced, and **no value crosses from the SM column into a native
one.** The fence is the whole design: if a native cell ever reads an SM cell, this file has
become the thing it exists to avoid.

## NECESSITY: a derived-vs-assigned ledger does not exist anywhere
⛔ Re-derivation has fired 25x. Searched the claims index for `derived` (36), `assigned` (3),
`free parameter` (3), `input` (16), `anomaly` (17) -- the pieces are scattered across
`pf/colour.py`, `pf/currency.py`, `pf/hypercharge.py`, `host/gauge_fillout.py` and
`host/predictive_bench.py`, and **none of them compares the two accounting systems.**
⚠ Individual native numbers ARE established elsewhere and this file **quotes and re-runs them
rather than re-deriving them** -- `predictive_bench` keeps ownership of Koide / lepton ratios /
`n_s` / `A_s`, `pf/colour.py` of the su(3) census, `pf/currency.py` of `order|30`. **This file
owns only the COMPARISON.**

## LINEAR: a table, no state, no iteration
⚑ Each row is an independent evaluation. Nothing accumulates, nothing is walked.
⛔ **NO INDEX, AND THE ROW LABEL IS NOT A KEY INTO A RESULT TABLE.** Each native cell calls the
real derivation; each SM cell computes from SM inputs in-line. **If a cell becomes a literal
copied from elsewhere, it is a name standing for a place and the row is a lie.**

## CONTAMINATION: this file deliberately HOLDS SM values, which is new and must be fenced
⛔⛔⛔ **ENGINE RULE 3 forbids SM tokens in executable code, and `pf/audit.py` enforces it.**
This file **intentionally** carries SM quantities (`M_Z`, `alpha`, `G_F`, measured
`sin^2 theta_W`) because the instruction is to compute the SM side its own way. Therefore:
⚑ **IT LIVES IN `host/`, NOT `pf/`** -- `pf/` is the native stack and stays clean.
⚑ **Every SM constant is in ONE clearly-named block, flagged as SM, and used ONLY in SM cells.**
⚑ **It must not be imported by any `pf/` module.** A gate asserts that.
⛔ **AND IT MAKES NO MASS-ENERGY-EQUIVALENCE CLAIM (RULE 2).** Lepton *ratios* are
dimensionless; no mass is founded on `E=mc^2` in the native column.
⚠ **`pf/audit.py` WILL SEE THESE TOKENS.** It already excludes `host/hypercharge`-style
comparison files by flagging them comparison-only; if the audit fires on this file that is the
audit working, and the fix is to declare it there, **not** to rename anything.

## TAPPABILITY: the verdict column is the output, and it must be machine-readable
⚑ Each row emits a VERDICT from a fixed vocabulary -- `NATIVE-DERIVES / SM-ASSIGNS`,
`SM-COMPUTES / NATIVE-FAILS`, `BOTH`, `NEITHER` -- so the ledger can be counted, not just read.
⚑ A row where the framework FAILS is reported **first and loudest**: that is the error-highlight
the CO asked for, and a comparison that only prints wins is useless.

## THE CONTROLS THAT MUST FIRE
1. **THE FENCE:** a gate asserting no native cell's value depends on an SM constant -- perturb
   an SM input and every `NATIVE-*` cell must be **bit-identical**.
2. **THE KNOWN FAILURE:** `sin^2 theta_W` must come out as a FAILURE at ~121 sigma. If this
   file ever reports it as agreement, the fence has broken.
3. **NO SILENT WINS:** the verdict counts must sum to the row count.
4. ⛔ **EXACT COUNTS ON STRUCTURE, `===`, NEVER INEQUALITIES**, for every count-type row
   (`N_c = 3`, three currencies, 119, 24).

## NOT
⛔ **NO SILICON. NO RTL. NO ORBIT** -- every orbital `*vs*` file stays record.
⛔ **NO CLAIM THAT AGREEMENT VALIDATES THE FRAMEWORK.** Where the SM has no prediction, "the
framework predicts and the SM does not" is a statement about SCOPE, not about correctness.
⛔ **AND NO INVERSION-THEN-MATCH.** F17's own words for rows where the target entered the
derivation; those are printed and **never** counted as a win.
