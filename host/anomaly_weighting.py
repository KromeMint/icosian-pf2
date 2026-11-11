#!/usr/bin/env python3
# =====================================================================================
# anomaly_weighting.py -- F14's SECOND ESCAPE IS CLOSED, AND THE CONTROL SAYS SO.
#
# gauge_fillout.py measured F14's anomaly condition, recorded a HARD NEGATIVE -- over all
# nine irreps, 0 of 19,683 triality assignments satisfy both sums with DIMENSION weights
# -- and then stopped at an honest boundary, in its own words:
#     "this is ENUMERATION, NOT SELECTION"
#     "AND THIS IS WHERE I STOP. F14 does not state t per irrep, so I CANNOT say which
#      assignment is physical -- and picking one that works is exactly the fit the work
#      order forbids."
# It named exactly three escapes:
#     "Either the content is a SUBSET, or the weighting is not by dimension, or t is not
#      free per irrep."
# ⇒ THIS FILE TESTS THE SECOND ONE AND ONLY THE SECOND. It chooses no content, no t, and
#   does not search for a weight that vanishes.
#
# ⚑ THE ALTERNATIVE WEIGHT IS DERIVED AND IT PREDATES THE QUESTION. pf/observables.py
#   established, an hour earlier and for an unrelated reason, that EVERY character on the
#   generator class is a UNIT in Z[phi] except dim 5 which is exactly 0 -- so the Galois
#   norm of lambda_d = (12/d).chi_d(S) collapses to (12/d)^2 and
#        sqrt|N(lambda_d)| = 12 / dim_d        weights {12,6,6,4,4,3,3,0,2}
#   THAT IS A WEIGHTING "NOT BY DIMENSION" THAT CAME OUT OF THE CARRIER'S OWN TRANSPORT
#   SPECTRUM BEFORE THIS QUESTION WAS ASKED. It is the only reason using it is not fitting.
#
# ⛔ THE DECISIVE CONTROL IS A MADE-UP WEIGHT. If (d+1) also gave zero, a zero under the
#   spectral weight would prove nothing -- the sweep would just be returning zero for
#   everything handed to it.
#
# ⚠ AND IT CORRECTS MY OWN MEMORY INDEX. MEMORY.md claims F14's anomaly "SELECTS the matter
#   lattice {1,3,3',5}". The matter lattice admits solutions under EVERY weighting tried,
#   so it does not discriminate and "selects" is not supported.
#
# ⛔ NO MASS, NO ENERGY, NO ELECTRIC CHARGE. F14: "Q = T3 + Y is MASS-FOUNDED and NOT
#   used." The weights are DIMENSIONLESS spectral integers -- the work order's STRUCK item 2
#   and F15's "clean (NO MASS INPUT)" audit both apply. No RTL. NO SILICON.
# =====================================================================================
import itertools
import sys

OUT, GATES = [], []


def ck(label, ok, detail=""):
    GATES.append((label, bool(ok)))
    OUT.append("  [%s] %-56s %s" % ("PASS" if ok else "FAIL", label, detail))


def note(label, val):
    OUT.append("  (note) %-56s %s" % (label, val))


# Y6 = -(2t + 3w) mod 6, balanced to -3..2 -- built exactly as gauge_fillout.py does it.
Y_OF = {}
for _t in range(3):
    for _w in range(2):
        Y_OF[(_t, _w)] = (((-(2 * _t + 3 * _w)) % 6) - (-3)) % 6 - 3

# sqrt|N(lambda_d)| = 12/dim_d, from pf/observables.py. dim 5 carries 0 because its
# character on the generator class is EXACTLY 0.
SPECTRAL = {1: 12, 2: 6, 3: 4, 4: 3, 5: 0, 6: 2}

# w is FORCED by F14's central-character split: vector {1,3,3',4,5} / spinor {2,2',4',6}.
NAMED = [
    ("ALL NINE irreps", [(1, 0), (3, 0), (3, 0), (4, 0), (5, 0),
                         (2, 1), (2, 1), (4, 1), (6, 1)]),
    ("MATTER {1,3,3',5}", [(1, 0), (3, 0), (3, 0), (5, 0)]),
    ("VECTOR {1,3,3',4,5}", [(1, 0), (3, 0), (3, 0), (4, 0), (5, 0)]),
    ("SPINOR {2,2',4',6}", [(2, 1), (2, 1), (4, 1), (6, 1)]),
]

WEIGHTS = [("dim", lambda d: d),
           ("12/dim (DERIVED)", lambda d: SPECTRAL[d]),
           ("all ones", lambda d: 1),
           ("d+1 (MADE UP)", lambda d: d + 1)]


def sweep(content, wt):
    hits = tries = 0
    for ts in itertools.product(range(3), repeat=len(content)):
        tries += 1
        s1 = s3 = 0
        for i, (d, w) in enumerate(content):
            y = Y_OF[(ts[i], w)]
            W = wt(d)
            s1 += W * y
            s3 += W * y ** 3
        if s1 == 0 and s3 == 0:
            hits += 1
    return hits, tries


def main():
    OUT.append("=" * 96)
    OUT.append("F14's SECOND ESCAPE: IS THE WEIGHTING NOT BY DIMENSION?")
    OUT.append("=" * 96)
    note("Y6 over the six gradings", [Y_OF[(t, w)] for t in range(3)
                                      for w in range(2)])
    note("the DERIVED spectral weight sqrt|N(lambda_d)|",
         {d: SPECTRAL[d] for d in sorted(SPECTRAL)})
    OUT.append("")
    OUT.append("  %-22s %s" % ("content", "".join("%20s" % n for n, _ in WEIGHTS)))
    tbl = {}
    for label, content in NAMED:
        row = []
        for wn, wf in WEIGHTS:
            h, t = sweep(content, wf)
            row.append((wn, h, t))
        tbl[label] = row
        OUT.append("  %-22s %s" % (label,
                                   "".join("%12s of %-5d" % (h, t)
                                           for _, h, t in row)))

    nine = {wn: h for wn, h, _ in tbl["ALL NINE irreps"]}
    ck("the DIMENSION weight gives 0 of 19,683 -- gauge_fillout's hard negative, "
       "reproduced", nine["dim"] == 0,
       "the sweep is the same one, so this is a cross-check of the harness")
    ck("⚑ AND THE DERIVED 12/dim WEIGHT ALSO GIVES 0 of 19,683 -- ESCAPE 2 IS CLOSED",
       nine["12/dim (DERIVED)"] == 0,
       "a weighting derived from the transport spectrum, for an unrelated reason, "
       "an hour before this question -- so it is not a fit")
    ck("⛔ CONTROL: a MADE-UP weight (d+1) gives a NONZERO count, so the zero is NOT "
       "automatic", nine["d+1 (MADE UP)"] > 0,
       "%d of 19,683 -- if this had read 0 the result above would prove nothing"
       % nine["d+1 (MADE UP)"])
    ck("⛔ CONTROL: the unweighted sum gives many solutions, so the condition is not "
       "empty", nine["all ones"] > 100,
       "%d of 19,683 -- the zero is a property of the WEIGHTING, not of the sums"
       % nine["all ones"])

    mat = {wn: h for wn, h, _ in tbl["MATTER {1,3,3',5}"]}
    note("MATTER lattice counts across all four weightings", mat)
    ck("⚠ THE MATTER LATTICE DOES NOT DISCRIMINATE -- it admits solutions under EVERY "
       "weighting", all(v > 0 for v in mat.values()),
       "⇒ MEMORY.md's \"the anomaly SELECTS the matter lattice\" IS NOT SUPPORTED, "
       "and the index is corrected, not just this file")

    spn = {wn: h for wn, h, _ in tbl["SPINOR {2,2',4',6}"]}
    note("SPINOR counts across all four weightings", spn)

    OUT.append("")
    OUT.append("  ⇒ F14's THREE ESCAPES NARROW TO TWO. The weighting being 'not by")
    OUT.append("    dimension' does NOT rescue the full nine-irrep content: the one")
    OUT.append("    alternative the geometry actually supplies gives the SAME hard zero.")
    OUT.append("    What remains open is EXACTLY what gauge_fillout left open --")
    OUT.append("    the content is a SUBSET, or t is not free per irrep.")
    OUT.append("  ⛔ AND I STOP THERE FOR THE SAME REASON IT DID. F14 does not state t")
    OUT.append("    per irrep. Choosing one that works is the fit the work order forbids,")
    OUT.append("    and closing an escape is not permission to pick among the rest.")

    bad = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad), len(GATES)))
    for l in bad:
        OUT.append("  FAILED: %s" % l)
    OUT.append("ANOMALY_WEIGHT_%s" % ("PASS" if not bad else "FAIL"))
    print("\n".join(OUT))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
