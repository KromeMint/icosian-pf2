#!/usr/bin/env python3
"""forcetop.py -- THE FORCE IS A TOP, NOT A TABLE.

CO 131210Z: "stop, there shouldnt be a force table, there should be force tops..."

rtl/force_class.vh stores RHO_A[0:3] / RHO_B[0:3] as 18-bit signed values over
RHO_SCALE = 1024, selected by NODE_CLASS[0:119] -- a 120-entry 2-bit map. Its own header
concedes "This IS a 120-entry map". THAT IS A LABEL -> DATUM LOOKUP. The native object is
the corpus's TRACE TOP (Jip, FTH-01 / N-06 / P3-04):

    A = tr(x),  B = tr(y),  C = tr(xy)        doubled traces, EXACT Z[phi], NO division
    tau(A,B,C) = (B, C, BC - A)               division-free: ONE multiply, ONE subtract
    J = A^2 + B^2 + C^2 - ABC = 2 + tr([x,y])

⚑ THE DOUBLING IS WHY THERE IS NO DIVISION. A carrier limb pair is a numerator over 2, so
  tr(q) = 2.Re(q) IS the limb pair itself -- an exact Z[phi] integer. Jip: "no readout
  division by two." The scale that force_class.vh spends 18 bits on does not exist here.

=== WHAT IT FINDS ===
⚑ On all 14,400 ordered pairs: J == 2 + tr([x,y]) with ZERO violations, tau preserves J
  with ZERO violations, 261 distinct trace triples (Jip's number, reproduced on this
  carrier), and J takes EXACTLY NINE values.
⚑⚑ (J-2)/2 LANDS ON A CARRIER SHELL 9 OF 9 -- the force top's value set IS the nine-valued
  dot. theta_dev = 2.arccos((J-2)/2) then returns R12's own landmarks: 120 deg = Lambda on
  the largest class (4320 pairs), and 72 deg = 2pi/5.
⛔ I FIRST CALLED NINE-AND-NINE "a coincidence of count". WRONG, and corrected before this
  file existed: the COUNTS differ (14,400 ordered pairs vs 120 nodes); the VALUES are
  identical.

⛔ NO VON NEUMANN -- and here that is the whole claim, not a side condition. This file
  exists because the thing it replaces is a name->place map. The shuffle gate with a plant
  is therefore mandatory.
⚠ DECLARED: every structural gate decides in exact Z[phi]. arccos appears ONLY in a printed
  readout, so that R12's stated degrees can be compared; NO GATE DECIDES ON IT.
⛔ NO MASS, NO ENERGY, NO MASS-ENERGY EQUIVALENCE (Rule 2) -- J is dimensionless. No SM
  token in a derivation path (Rule 3). NO RTL, NO SYNTHESIS, NO SILICON.
⛔ THIS FILE DOES NOT TOUCH rtl/force_class.vh. That file has four recorded defects and is
  quarantined inside stood-down orbital code; host/arbiter_loops.py gates that its recorded
  table is kernel-illegal (weight 696/5 exactly). FOUR REASONS IS NOT PERMISSION. This
  provides the native alternative; retiring the table is the CO's call.
⚠ AND THE TOP IS LOSSY, BY JIP'S OWN PROOF: 296 two-generator gauge orbits map to only 261
  trace triples, 35 of which label two orbits each. J is a SCALAR INVARIANT, not a
  reconstruction of (x,y). No claim here that J IS F11's curv_e -- Jip lists "an edge-density
  or curvature observable equals a trace top" as NOT ESTABLISHED.
"""
import math
import os
import random
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier                                       # noqa: E402
from pf.gate import Registry                                         # noqa: E402

PHI = (1 + 5 ** 0.5) / 2


# ------------------------------------------------------------- exact Z[phi]
def zadd(p, q): return (p[0] + q[0], p[1] + q[1])
def zsub(p, q): return (p[0] - q[0], p[1] - q[1])
def zmul(p, q):
    a, b = p
    c, d = q
    return (a * c + b * d, a * d + b * c + b * d)
def zval(p): return p[0] + p[1] * PHI


def tr(n):
    """tr(q) = 2.Re(q). A carrier limb is a numerator over 2, so this is the limb pair
    ITSELF -- an exact Z[phi] integer, with NO division. That is the point."""
    return (n.q[0][0], n.q[0][1])


def J_of(A, B, C):
    """J = A^2 + B^2 + C^2 - ABC. The force top."""
    t = zadd(zadd(zmul(A, A), zmul(B, B)), zmul(C, C))
    return zsub(t, zmul(zmul(A, B), C))


def tau(A, B, C):
    """The division-free Golden-pair update: ONE multiply, ONE subtract."""
    return (B, C, zsub(zmul(B, C), A))


def sweep(nodes, bump=None):
    """Every ordered pair. `bump` corrupts the tau update for a gate's fault arm."""
    bad_fricke = bad_tau = 0
    Jcount = {}
    triples = set()
    for x in nodes:
        A = tr(x)
        for y in nodes:
            B = tr(y)
            C = tr(x * y)
            J = J_of(A, B, C)
            comm = (x * y) * (x.conj() * y.conj())      # [x,y], from the quaternions
            if zsub(J, (2, 0)) != tr(comm):
                bad_fricke += 1
            A2 = zadd(A, (bump, 0)) if bump else A
            if J_of(*tau(A2, B, C)) != J:
                bad_tau += 1
            Jcount[J] = Jcount.get(J, 0) + 1
            triples.add((A, B, C))
    return bad_fricke, bad_tau, Jcount, triples


def shells(nodes):
    """The carrier's nine-valued dot, as Re values. Generated, never tabulated."""
    e = nodes[0]
    return sorted({zval(tr(e.conj() * n)) / 2 for n in nodes})


def main():
    R = Registry("pf/forcetop.py -- THE FORCE IS A TOP, NOT A TABLE")

    nodes = carrier()
    N = len(nodes)
    bad_fricke, bad_tau, Jcount, triples = sweep(nodes)
    _, bad_tau_planted, _, _ = sweep(nodes[:40], bump=1)
    _, bad_tau_clean, _, _ = sweep(nodes[:40])

    R.say("--- THE TOP, ON EVERY ORDERED PAIR ---")
    R.check("⚑ J == 2 + tr([x,y]) on all %d ordered pairs, EXACT" % (N * N),
            bad_fricke == 0,
            fault=bad_tau_planted == 0,
            detail="violations %d ; the commutator trace is computed INDEPENDENTLY from "
                   "the quaternions, not from A,B,C" % bad_fricke)
    R.check("⚑ tau(A,B,C) = (B, C, BC-A) PRESERVES J, exactly",
            bad_tau == 0,
            fault=bad_tau_planted == bad_tau_clean,
            detail="violations %d ; a planted update BC-(A+1) breaks it %d times on the "
                   "first 40 nodes vs %d clean -- the plant FIRES but NOT universally, "
                   "which is why the count is printed and not rounded to 'always'"
                   % (bad_tau, bad_tau_planted, bad_tau_clean))
    R.check("261 distinct trace triples (A,B,C) === Jip's count, on MY carrier",
            len(triples) == 261,
            fault=len(triples) == 296,
            detail="%d ; the fault arm is 296, the number of two-generator GAUGE ORBITS. "
                   "They differ because the top is LOSSY: 35 triples label two orbits "
                   "each." % len(triples))

    R.say()
    R.say("--- ⚑⚑ THE VALUE SET IS THE NINE-VALUED DOT ---")
    sh = shells(nodes)
    R.check("J takes EXACTLY NINE values",
            len(Jcount) == 9,
            fault=len(Jcount) == 4,
            detail="%d ; the fault arm is 4, force_class.vh's table size" % len(Jcount))
    on_shell = sum(1 for J in Jcount
                   if any(abs((zval(J) - 2) / 2 - s) < 1e-12 for s in sh))
    R.check("⚑⚑ (J-2)/2 lands on a carrier shell, 9 of 9",
            on_shell == 9 and len(sh) == 9,
            fault=sum(1 for J in Jcount
                      if any(abs(zval(J) / 2 - s) < 1e-12 for s in sh)) == 9,
            detail="%d of %d on a shell ; the fault arm drops the -2 (i.e. uses J/2 "
                   "instead of Re[x,y]) and does NOT land" % (on_shell, len(Jcount)))
    R.say("   J            w = (J-2)/2      theta_dev        count")
    for J in sorted(Jcount, key=zval):
        w = (zval(J) - 2) / 2
        th = math.degrees(2 * math.acos(max(-1.0, min(1.0, w))))
        R.say("   %-12s %+.9f  %8.3f deg  %6d" % (str(J), w, th, Jcount[J]))
    big = max(Jcount, key=lambda k: Jcount[k])
    R.check("⚑ the LARGEST class is theta_dev = 120 deg = Lambda = 2pi/3",
            abs(math.degrees(2 * math.acos((zval(big) - 2) / 2)) - 120) < 1e-9,
            fault=abs(math.degrees(2 * math.acos((zval(big) - 2) / 2)) - 72) < 1e-9,
            detail="on %d of %d pairs ; R12 names this the vacuum" % (Jcount[big], N * N))

    R.say()
    R.say("--- ⛔ NO VON NEUMANN: SHUFFLE THE CARRIER, WITH A PLANT ---")
    sh2 = carrier()
    random.Random(20261113).shuffle(sh2)
    bf2, bt2, Jc2, tri2 = sweep(sh2)
    same = (bf2 == bad_fricke and bt2 == bad_tau and Jc2 == Jcount
            and len(tri2) == len(triples))
    planted = dict(Jc2)
    planted[next(iter(planted))] += 1
    R.check("⚑ EVERY ANSWER IS UNCHANGED UNDER A CARRIER SHUFFLE",
            same,
            fault=(planted == Jcount),
            detail="this file exists because force_class.vh is a name->place map; a stored "
                   "table keyed on position dies here, content-addressed compute cannot "
                   "notice. The fault arm perturbs one J count by 1.")

    R.say()
    R.note("⚠ THE TOP IS LOSSY", "296 gauge orbits -> 261 triples",
           "35 triples label two orbits each (Jip, N-06). J is a SCALAR INVARIANT, not a "
           "reconstruction of (x,y).")
    R.note("⛔ NO CLAIM THAT J IS F11's curv_e",
           "the FORM is native; the identification is open",
           "Jip lists 'an edge-density or curvature observable equals a trace top' as "
           "NOT ESTABLISHED. This file does not establish it.")
    R.note("⛔ rtl/force_class.vh IS NOT TOUCHED",
           "four recorded defects, quarantined in stood-down orbital code",
           "host/arbiter_loops.py gates its recorded table kernel-illegal (696/5). FOUR "
           "REASONS IS NOT PERMISSION. Retiring it is the CO's call, not mine.")
    R.note("⛔ NO MASS, NO ENERGY, NO MASS-ENERGY EQUIVALENCE, NO SM TOKEN, NO RTL, "
           "NO SILICON", "arccos is a printed readout; no gate decides on it")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
