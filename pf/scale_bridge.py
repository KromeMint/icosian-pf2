#!/usr/bin/env python3
"""scale_bridge.py -- ONE DECLARED DIMENSIONAL CHOICE: THE EDGE IS THE COMPTON OVER FIVE.

CO's design, in his words: "It will set the scale length of the group edge to a set physical
value. I know this isn't a derived native thing, but it is going to be accepted as a single
choice for now because I suspect with the invariance scalar of this thing, any scale we choose
could be interesting and contain some scalar version of what we are looking for. ... I want it
to be able to set this edge length based on the idea it takes 5 hops to cross the group. The
default scale should be the compton/5 because that would leave one edge to the other a full
compton."

=== ⛔⛔⛔ DECLARED CONTAMINATION. READ THIS BEFORE USING ANY NUMBER BELOW. ===
lambda_C = h/(m_e c) IS MASS-FOUNDED. ENGINE RULE 2 forbids quantities founded on
mass-energy equivalence, and this violates it KNOWINGLY, BY THE CO'S ORDER, as EXACTLY ONE
INPUT at EXACTLY ONE BOUNDARY. Therefore:
  · NOTHING in pf/ or host/ may import this module to derive a native result. It is a
    READOUT CONVERTER and nothing else.
  · Every number it emits is labelled SCALED, and a scaled number is not evidence about the
    framework. It cannot confirm or refute anything native.
  · The choice is ONE SCALAR. If it ever becomes two, or becomes a fitted parameter, the
    quarantine has failed and this file is the place that must say so.

=== WHY HIS CHOICE IS GEOMETRICALLY NATURAL AND NOT ARBITRARY ===
Two facts the carrier already hands over, both re-verified here:
  1. The nearest-neighbour dot is phi/2 = cos 36 deg EXACTLY, so ONE EDGE SUBTENDS 36 deg.
  2. The graph diameter is 5, and EXACTLY ONE node sits at distance 5 -- the antipode
     (shell census {0:1, 1:12, 2:32, 3:42, 4:32, 5:1}).
⇒⇒ AND 5 x 36 deg = 180 deg EXACTLY. So "five hops to cross the group" is not merely a graph
  count that happens to be 5: it is an EXACT ANGULAR GEODESIC -- five 36-degree steps reach
  the antipode on the nose, and the 5-hop path IS the half great circle.
  THAT is what makes "edge = lambda_C / 5" a principled single choice rather than a guess.

=== THE NATIVE FORM: THE 5 IS A HOP COUNT, NOT A DIVISOR ===
If the EDGE is the unit, then the diameter is 5 edges and the Compton is 5 edges, and there is
NO DIVISION ANYWHERE. The 5 lives in the graph, where it is measured. A /5 would be unhosted
(N(5) = 25, not a power of four), so pushing it into the datapath would import exactly the
disease pf/scale.py was written to find. The bridge is ONE LOADED SCALAR at readout.

⚠ ARC vs CHORD, STATED BECAUSE IT IS A REAL AMBIGUITY AND THE ANSWERS DIFFER:
  CO's wording ("5 hops ... one edge to the other a full compton") is the ARC-LENGTH reading:
  five edge-arcs sum to lambda_C. Then the carrier is a 3-sphere of radius R = lambda_C/pi,
  because the 5-hop path is the half great circle. The CHORD reading (antipodal straight-line
  distance = lambda_C) gives R = lambda_C/2 instead. THIS FILE USES THE ARC READING, which is
  his, and prints the chord radius alongside so the convention is never silent.

⚠ DECLARED: the ONLY float-valued content is the dimensional readout, which is the point of
  the file. Every STRUCTURAL gate (angles, counts, hosting) is exact.
⛔ NO RTL, NO DATAPATH, NO SILICON here -- this is the host-side derivation that determines
  what an RTL top would have to hold.
"""
import math
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, identity                             # noqa: E402
from pf.exact import Q5                                              # noqa: E402
from pf.gate import Registry                                         # noqa: E402
from pf.scale import hosted, norm, fmt_hosted, is_pow4               # noqa: E402

PHI = Q5(0, 1)
ONE = Q5(1, 0)

# ---- THE ONE DECLARED INPUT. CODATA 2018. Mass-founded, quarantined, CO-ordered. --------
LAMBDA_C       = 2.42631023867e-12     # m, electron Compton wavelength h/(m_e c)
LAMBDA_C_BAR   = 3.8615926796e-13      # m, reduced  hbar/(m_e c) -- printed, NOT the default
HOPS_TO_CROSS  = 5                     # MEASURED below, not assumed


def shells(NS):
    """BFS shell census from node 0 under the adjacency predicate."""
    n = len(NS)
    nbr = [[j for j in range(n) if j != i and NS[i].adjacent(NS[j])] for i in range(n)]
    dist = [-1] * n
    dist[0] = 0
    front = [0]
    while front:
        nxt = []
        for i in front:
            for j in nbr[i]:
                if dist[j] < 0:
                    dist[j] = dist[i] + 1
                    nxt.append(j)
        front = nxt
    cen = {}
    for d in dist:
        cen[d] = cen.get(d, 0) + 1
    return cen, dist, nbr


def main():
    R = Registry("pf/scale_bridge.py -- EDGE := lambda_C / 5, ONE DECLARED CHOICE")
    NS = carrier()
    e = identity(NS)
    cen, dist, nbr = shells(NS)

    # ---- 1. THE PREMISE: 5 HOPS, AND EXACTLY ONE NODE AT 5 ------------------------------
    # pf/shadow.py already measures the antipodal distance; recomputed here so the bridge
    # does not rest on a cited number.
    R.note("shell census from a node", cen)
    far = [i for i in range(len(NS)) if dist[i] == 5]
    antipode = NS[0].neg()
    R.check("the diameter is 5 and EXACTLY ONE node sits there -- and it is the ANTIPODE",
            cen == {0: 1, 1: 12, 2: 32, 3: 42, 4: 32, 5: 1}
            and len(far) == 1 and NS[far[0]] == antipode,
            fault=(len(far) == 2),
            detail="census %s. 'Five hops to cross the group' is EXACT: one node at "
                   "distance 5, and it is -v. (Control: an EXACT count of 1 -- two nodes at "
                   "max distance must fail.)" % (cen,))

    # ---- 2. ONE EDGE SUBTENDS 36 DEGREES, EXACTLY, AND 5 x 36 = 180 ---------------------
    # The NN dot is 4<p,q> = (0,2) i.e. <p,q> = phi/2 = cos 36 deg. Structural gate: the
    # LIMB PAIR, not the angle. The angle is the readout.
    nn = {NS[0].dot4(NS[j]) for j in nbr[0]}
    R.note("4<p,q> over the 12 neighbours", nn)
    half_phi = PHI / Q5(2, 0)
    nn_exact = (len(nn) == 1 and next(iter(nn)) == (0, 2))
    ang = math.degrees(math.acos(half_phi.approx()))
    R.check("every edge subtends the SAME angle, 4<p,q> === (0,2) ⇒ cos = phi/2 = 36 deg",
            nn_exact and abs(ang - 36.0) < 1e-9,
            fault=(len(nn) != 1),
            detail="one limb pair on all 12 neighbours, readout %.9f deg. (Control: a spread "
                   "in the dot would mean edges of different angular length and the whole "
                   "'5 hops = one crossing' construction would be ill-defined.)" % ang)
    R.check("⚑ 5 HOPS x 36 deg === 180 deg EXACTLY -- the 5-hop path IS the half great circle",
            HOPS_TO_CROSS * 36 == 180 and abs(HOPS_TO_CROSS * ang - 180.0) < 1e-8,
            fault=(4 * 36 == 180),
            detail="this is why CO's choice is PRINCIPLED and not arbitrary: the hop count "
                   "and the angular geodesic agree exactly, so 'edge = lambda_C/5' makes the "
                   "antipodal ARC exactly one Compton. (Control: 4 hops must NOT reach 180.)")

    # ---- 3. THE 5 IS A HOP COUNT. A /5 WOULD BE UNHOSTED. -------------------------------
    h5 = hosted(Q5(5, 0))
    R.check("5 is NOT a hosted scale ⇒ keep it as a HOP COUNT, never a datapath divisor",
            h5 is None and is_pow4(F(25)) is None,
            fault=hosted(Q5(4, 0)) is None,
            detail="N(5) = 25, not a power of four. So if the EDGE is the unit, the diameter "
                   "is 5 edges and the Compton is 5 edges and NO DIVISION EXISTS -- the 5 "
                   "stays in the graph where it is measured. Pushing it into the datapath "
                   "would import the exact disease pf/scale.py was built to find. (Control: "
                   "4 IS hosted, so the predicate discriminates.)")

    # ---- 4. THE BRIDGE ITSELF, LABELLED SCALED ------------------------------------------
    edge = LAMBDA_C / HOPS_TO_CROSS
    R.note("⛔ DECLARED INPUT  lambda_C = h/(m_e c)", "%.11e m" % LAMBDA_C,
           "MASS-FOUNDED. Violates ENGINE RULE 2 knowingly, by CO order, as ONE input.")
    R.note("SCALED  EDGE = lambda_C / 5", "%.11e m" % edge, "the single choice")
    R.note("SCALED  antipodal ARC = 5 edges", "%.11e m" % (5 * edge),
           "= lambda_C exactly, which is the point of the choice")
    R.note("SCALED  3-sphere radius, ARC reading  R = lambda_C/pi",
           "%.11e m" % (LAMBDA_C / math.pi), "CO's convention: 5 arcs = half great circle")
    R.note("SCALED  3-sphere radius, CHORD reading R = lambda_C/2",
           "%.11e m" % (LAMBDA_C / 2), "printed so the convention is never silent")
    R.note("SCALED  edge under the REDUCED Compton (NOT the default)",
           "%.11e m" % (LAMBDA_C_BAR / 5), "hbar/(m_e c)/5, for comparison only")

    # ---- 5. IS THE CHOSEN SCALE ITSELF NEAR A HOSTED VALUE? WITH A CONTROL. -------------
    # ⛔ THIS IS WHERE NUMEROLOGY WOULD ENTER, SO IT GETS A CONTROL BEFORE A CONCLUSION.
    #   log(phi)/log(2) is irrational, so {phi^n . 2^k} is DENSE in the positive reals and
    #   ANY target can be approximated. A "good fit" is therefore meaningless unless random
    #   targets of the same size fit WORSE. That comparison is the gate.
    def best_fit(x, nmax=40, kmax=60):
        lx = math.log(x)
        lp, l2 = math.log(PHI.approx()), math.log(2.0)
        best = None
        for n in range(-nmax, nmax + 1):
            k = round((lx - n * lp) / l2)
            if abs(k) > kmax:
                continue
            val = n * lp + k * l2
            rel = abs(math.expm1(lx - val))
            if best is None or rel < best[0]:
                best = (rel, n, k)
        return best

    rel, n_, k_ = best_fit(edge)
    rng = __import__("random")
    rng.seed(1)                                      # fixed seed: the control is reproducible
    ctrl = [best_fit(edge * math.exp(rng.uniform(-math.log(10), math.log(10))))[0]
            for _ in range(400)]
    better = sum(1 for c in ctrl if c < rel)
    pct = 100.0 * better / len(ctrl)
    R.note("closest hosted form to EDGE", "phi^%d . 2^%d, relative error %.3e" % (n_, k_, rel))
    R.note("CONTROL: 400 random targets within a decade", "%d fit BETTER (%.1f%%)"
           % (better, pct))
    R.check("⛔ THE EDGE IS NOT SPECIALLY CLOSE TO A HOSTED VALUE -- reported as a NEGATIVE",
            pct > 1.0,
            fault=(pct <= 1.0),
            detail="log(phi)/log(2) is irrational so {phi^n . 2^k} is DENSE: any target can "
                   "be approximated and a small residual proves NOTHING on its own. %.1f%% "
                   "of random targets in the same decade fit better or comparably, so the "
                   "edge's fit is UNREMARKABLE. ⇒ NO NUMEROLOGICAL CLAIM IS MADE ABOUT THE "
                   "CHOSEN SCALE, and if a later watch finds one it must beat this control "
                   "first. (Control: this gate FAILS if the fit were in the top 1%%, which "
                   "would be the interesting case and must not pass silently.)" % pct)

    # ---- 6. what the RTL would have to hold ---------------------------------------------
    R.note("⇒ WHAT AN RTL TOP MUST HOLD, AND IT IS ONE REGISTER",
           "the native state needs NO length at all -- the edge IS the unit. A "
           "scale_bridge_manip top therefore holds ONE loaded scalar (the edge in metres as "
           "an integer mantissa plus a power-of-two exponent s, the corpus node form) and "
           "applies it ONLY at readout, as the spec's ONE RIGHT-SHIFT. No divider, no /5, "
           "nothing per-tick. If it grows a second constant or a per-tick multiply, the "
           "quarantine has failed.")
    R.note("⚠ WHAT THIS CANNOT DO",
           "it cannot make a prediction. A scaled readout is a UNIT CONVERSION of a native "
           "number; it carries no new information and can neither confirm nor refute "
           "anything about the framework. CO said as much -- 'this isn't a derived native "
           "thing' -- and this file does not quietly upgrade it.")
    R.note("⛔ NO FITTED PARAMETER, NO SECOND SCALAR, NO SM TOKEN BEYOND THE DECLARED INPUT",
           "one input, one boundary, labelled at every use")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
