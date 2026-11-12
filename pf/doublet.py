#!/usr/bin/env python3
"""doublet.py -- THE DOUBLET RULE'S ARROW IS NOT SUPPLIED BY THE TICK, AND THE REASON IS A
PARITY OBSTRUCTION ON Z/10. A negative, with a named mechanism.

CO 112300Z: "we should be doing charge, and magnetism, and forces."

=== THE CORPUS'S CLAIM AND ITS OWN GRADE ===
The_Silence_the_Braid_the_Necklace_and_the_Gates, section 3:
    "The doublet rule (the hunter's clause, seated): UP-TYPE FROM DOWN-TYPE IS THE CHIRAL
     COLOUR ORDERING -- leading versus trailing under the flow orientation. ISOSPIN IS
     ORIENTATION; the paired classes' mirror-twinship is exactly why. CONDITIONAL on the
     arrow supplying the orientation -- THE HAND LIVES IN THE TICK, again."
It grades itself CONDITIONAL and names where the hand should come from. This file asks the
tick for it. ⛔ THE TICK DOES NOT HAVE IT, AND NEITHER DOES THE ACTION THAT REPLACES IT.

=== ⛔ 1. THE TWO-SIDED TICK CANNOT ORIENT A RING: IT DOES NOT PRESERVE THE BELT ===
C(q) = g5.q.g6 is two-sided, not a conjugation, so it need not preserve element order -- and
it does not. MEASURED: of the 30 belt seats (order 4), only 10 land back on the belt; the
other 20 scatter to orders {3, 5, 6, 10}.
⇒ The object the doublet rule needs oriented is the polar ring, which lives in the belt. An
  action that moves 20 of 30 seats off the belt cannot rotate a ring. THE TICK IS NOT
  AVAILABLE FOR THIS JOB. (This is consistent with M161's retraction: the tick does NOT
  preserve class functions, 118/120. Order is a class function.)

=== ⚑ 2. CONJUGATION IS AVAILABLE, AND THE RING SET IS INTRINSIC ===
Conjugation preserves element order, hence the belt. MEASURED: EVERY one of the 120
conjugators maps the 6 polar rings onto the 6 polar rings (6/6, no exceptions). So the ring
structure of pf/polarring.py is intrinsic to the carrier, not an artifact of how I found it.

=== ⛔⛔⛔ 3. BUT CONJUGATION REACHES ONLY THE *EVEN* ROTATIONS ===
Over ALL 120 conjugators x 6 rings, restricted to the (conjugator, ring) pairs where the ring
maps to ITSELF -- exactly 120 such pairs -- the induced action on the 10 beads is:
        rot 0  x12     rot 2  x12     rot 4  x12     rot 6  x12     rot 8  x12
        not a rotation x60
    ODD ROTATIONS REACHABLE: NONE. 0 of 120.
⇒ Conjugation realises exactly the EVEN subgroup {0,2,4,6,8} of Z/10 -- index 2.

=== ⛔⛔⛔ 4. AND THE TWO THINGS THAT ARE NEEDED ARE BOTH ODD ===
    · the FLOW STEP is +-1, because circle-distance +-1 IS the major currency +phi/2
      (pf/necklace.py: the bead order is the +phi/2 cycle). 1 is ODD.
    · the NECKLACE'S OWN SYMMETRY is rot 5: P P S P S . P P S P S has period 5, so its
      stabiliser in Z/10 is {0, 5}. 5 is ODD.
⇒⇒ NEITHER IS REACHABLE. The arrow the doublet rule is conditional on is NOT supplied by the
   tick (which cannot act on the belt at all) NOR by conjugation (which is parity-restricted).
   THE OBSTRUCTION IS THE PARITY OF THE ROTATION, and it is exact, not approximate.

=== ⛔⛔⛔ RE-DERIVATION CHECK #21, FIRED 120100Z ON THIS FILE'S OWN RESULT ===
THE CORPUS ALREADY STATES THIS AS A THEOREM, MORE STRONGLY THAN I DID, AND IT DIAGNOSES MY
TEST'S BLINDNESS BY NAME. The_Hunt_Codex, PART III ("C, P, T AS QUATERNION INVOLUTIONS
(CORRECTED)"), section 5 "The parity bit set at the origin (THEOREM structure / the free
choice)", verbatim:
    "The screw g5.x.g6 is a choice of handedness. Its mirror, g5^-1.x.g6^-1, builds the
     IDENTICAL arrangement -- verified. Therefore the handedness is total and uniform, but
     ITS SIGN CANNOT BE SEEN FROM WITHIN: NO INTERNAL OPERATION DISTINGUISHES THE WORLD FROM
     ITS MIRROR. This is the parity asymmetry proven before the ledger (R23): handedness
     exists, is total and uniform, and ITS SIGN IS A FREE Z2 TORSOR TRIVIALIZED ONLY BY THE
     ARBITER'S CHOICE."
⇒ MY NEGATIVE IS CORRECT AND IS NOW CORROBORATED BY A PRIOR THEOREM -- but it is NOT my
  finding, and the corpus's version is stronger: not merely "the rotations I tried are
  parity-restricted" but "NO internal operation can see the sign, in principle."
⛔⛔ AND SECTION 4 NAMES EXACTLY WHY MY INSTRUMENT COULD NOT HAVE SEEN THE ANSWER:
    "C and P (the two -conjugation-type maps) SWAP the charge-conjugate pair of families
     A <-> B; T FIXES each arrangement and reverses its internal arrow. THIS IS WHY THE FIRST
     DRAFT'S WITHIN-ONE-CLOCK TEST FOUND NO C, P, T: within a single arrangement C and P are
     INVISIBLE (THEY ACT BETWEEN ARRANGEMENTS) and T is INVISIBLE TO A SET-COMPARISON (IT
     ACTS ON THE TRAVERSAL). The seam carries the symmetries."
  I tested conjugation on a SINGLE ring and compared SETS -- a within-one-arrangement
  set-comparison. That is the corpus's own first-draft mistake, named and corrected before I
  made it again. The measurements below are correct as measurements; what they CANNOT do is
  decide whether an arrow exists, because C and P act BETWEEN arrangements (the corpus counts
  TEN: 5 colour x 2 charge-conjugate, "the decagon count, verified") and T acts on the
  TRAVERSAL, which a set comparison does not see.
⇒ WHAT SURVIVES AS MINE: the two measured facts, which the corpus does not state in this
  form -- (a) the two-sided tick moves 20 of 30 belt seats OFF the belt, and (b) carrier
  conjugation realises exactly the EVEN rotations of Z/10 on a self-mapped ring, 0 of 120 odd.
  Those are true, and they are the mechanism by which a WITHIN-ARRANGEMENT test must fail.
  THEY ARE NOT A PROOF THAT NO ARROW EXISTS. The corpus's torsor theorem is that, and it is
  the corpus's.
⚑ ALSO RECORDED, NOT YET TESTED: the corpus makes the free bit CONCRETE -- "the sign of the
  total arbiter lean. Summed over the four clocks the lean is -93 -- the arbiter chose BELOW,
  leaning into the fold. The mirror world would read +93." That is a measurable number I have
  not measured, and the four H30 clocks / ten arrangements are the object to build next.

=== WHAT THIS DOES AND DOES NOT SAY ===
⚑ It does NOT refute the doublet rule. The corpus already grades it CONDITIONAL; this names
  the specific reason the condition is not discharged by the mechanism the corpus points at.
⚑ It does NOT say no arrow exists. Something outside these two actions could supply one --
  an orientation chosen by hand, a chirality from the 600-cell's two enantiomorphic forms, or
  a mechanism I have not tested. ⛔ WHAT IS RULED OUT IS SPECIFICALLY: "the hand lives in the
  tick", read as the two-sided tick or as carrier conjugation. BOTH FAIL, FOR DIFFERENT
  REASONS. Nothing broader is claimed.
⚑ pf/polarring.py showed the 4:8 / 8:4 mirror is selected by WHICH SNARE IS EXCLUDED, so the
  mirror ambiguity is already closed WITHOUT an arrow. The arrow is needed for up-vs-down
  INSIDE a hexad (isospin), which is a different question and remains open.

⛔ NO MAGNETISM, NO ELECTRIC CHARGE (F14's Q = T3 + Y is mass-founded; ENGINE RULE 2).
⛔ No RTL, no datapath, NO SILICON. Exact Z[phi] arithmetic and integer counting only.
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier                                       # noqa: E402
from pf.gate import Registry                                         # noqa: E402
from pf.necklace import bead_cycle                                   # noqa: E402
from pf.polarring import belt_seats, polar_rings                     # noqa: E402

__all__ = ["induced_rotation", "tick_on_belt"]


def tick_on_belt(NS):
    """C(q) = g5.q.g6 applied to the belt. Returns (stayed, order census of the image)."""
    g5 = next(n for n in NS if n.order() == 5)
    g6 = next(n for n in NS if n.order() == 6)
    belt = set(belt_seats(NS))
    img = [g5 * n * g6 for n in belt]
    return sum(1 for q in img if q in belt), Counter(q.order() for q in img), len(belt)


def induced_rotation(conj, ring, K):
    """The bead rotation a conjugation induces on a ring that maps to ITSELF, or None.

    ⛔ ONLY MEANINGFUL FOR SELF-MAPPED RINGS. My first version asked for a 'rotation' on
      rings that conjugation sent to a DIFFERENT ring, where the question is ill-posed, and
      the answer came back as a meaningless mixture of 1, 2, 8, 9 and 'not-a-rotation'.
      Separating the two cases is what made the even-only structure visible.
    """
    cyc = bead_cycle(sorted(ring), K)
    if cyc is None:
        return None
    pos = {v: k for k, v in enumerate(cyc)}
    shifts = {(pos[conj[x]] - k) % 10 for k, x in enumerate(cyc)}
    return shifts.pop() if len(shifts) == 1 else None


def main():
    R = Registry("PF_DOUBLET")
    NS = carrier()
    belt = belt_seats(NS)
    rings, K = polar_rings(belt)
    IDX = {n: i for i, n in enumerate(belt)}

    # ---- 1. the tick does not preserve the belt -----------------------------------------
    stayed, census, nbelt = tick_on_belt(NS)
    R.note("orders of C(belt)", dict(census))
    R.check("⛔⛔⛔ THE TWO-SIDED TICK CANNOT ORIENT A POLAR RING BECAUSE IT DOES NOT "
            "PRESERVE THE BELT: only %d of %d order-4 seats land back on the belt, the other "
            "%d scatter to orders %s" % (stayed, nbelt, nbelt - stayed,
                                         sorted(k for k in census if k != 4)),
            stayed == 10 and nbelt == 30
            and sorted(census) == [3, 4, 5, 6, 10],
            fault=(stayed == nbelt), fault_must_be=False,
            detail="C(q) = g5.q.g6 is TWO-SIDED, not a conjugation, so it need not preserve "
                   "order -- and order is a class function, which M161 retracted the tick's "
                   "preservation of (118/120). The corpus says 'the hand lives in the tick'; "
                   "the tick does not act on the object that needs orienting. (Control: an "
                   "action preserving all 30 would make this gate vacuous.)")

    # ---- 2. conjugation is available, and the ring set is intrinsic ----------------------
    ringsets = {frozenset(r) for r in rings}
    all_map = 0
    for g in NS:
        conj = {i: IDX[g * belt[i] * g.conj()] for i in range(len(belt))}
        if {frozenset(conj[i] for i in r) for r in rings} == ringsets:
            all_map += 1
    R.check("⚑ CONJUGATION IS AVAILABLE AND THE RING SET IS INTRINSIC: every one of the %d "
            "conjugators maps the 6 polar rings ONTO the 6 polar rings" % len(NS),
            all_map == len(NS) == 120 and len(rings) == 6,
            fault=(all_map == 0), fault_must_be=False,
            detail="Conjugation preserves element order, hence the belt. ⇒ pf/polarring.py's "
                   "rings are a property of the carrier, not of how I searched for them.")

    # ---- 3. only the EVEN rotations are reachable ---------------------------------------
    acts, pairs = Counter(), 0
    for g in NS:
        conj = {i: IDX[g * belt[i] * g.conj()] for i in range(len(belt))}
        for r in rings:
            if frozenset(conj[i] for i in r) != frozenset(r):
                continue
            pairs += 1
            rot = induced_rotation(conj, r, K)
            acts["rot %d" % rot if rot is not None else "not a rotation"] += 1
    reach = sorted(int(k.split()[1]) for k in acts if k.startswith("rot"))
    odd = sorted({x for x in reach if x % 2})
    R.note("induced bead actions over all %d conjugators x 6 rings" % len(NS), dict(acts))
    R.check("⛔⛔⛔ CONJUGATION REACHES ONLY THE *EVEN* ROTATIONS -- exactly {0,2,4,6,8}, "
            "twelve each, and NOT ONE ODD ROTATION in %d self-mapped (conjugator, ring) "
            "pairs" % pairs,
            pairs == 120 and odd == []
            and sorted(set(reach)) == [0, 2, 4, 6, 8]
            and all(acts["rot %d" % r] == 12 for r in (0, 2, 4, 6, 8)),
            fault=(odd != []), fault_must_be=False,
            detail="the even subgroup of Z/10, index 2. 5 x 12 = 60 rotations + 60 "
                   "non-rotations = %d. EXACT COUNTS. (Control: the EVEN rotations ARE "
                   "reached, 12 each, so the sweep is not blind -- a sweep finding nothing "
                   "at all would prove only that it cannot see.)" % pairs)

    # ---- 4. and both needed rotations are odd -------------------------------------------
    pat = "PPSPSPPSPS"
    period = next(p for p in range(1, 11) if pat[p:] + pat[:p] == pat)
    R.check("⛔⛔⛔ AND THE TWO ROTATIONS THE DOUBLET RULE NEEDS ARE BOTH ODD, SO BOTH ARE "
            "UNREACHABLE: the FLOW STEP is +-1 (circle-distance +-1 IS the major currency "
            "+phi/2, so the bead order is the +phi/2 cycle), and the NECKLACE'S OWN "
            "SYMMETRY is rot %d (P P S P S . P P S P S has period %d)" % (period, period),
            period == 5 and 1 % 2 == 1 and period % 2 == 1
            and 1 not in reach and period not in reach,
            fault=(1 in reach), fault_must_be=False,
            detail="⇒⇒ THE ARROW THE DOUBLET RULE IS CONDITIONAL ON IS SUPPLIED BY NEITHER "
                   "THE TICK (which cannot act on the belt) NOR CONJUGATION (which is "
                   "parity-restricted). THE OBSTRUCTION IS THE PARITY OF THE ROTATION, and "
                   "it is exact. (Control: if rot 1 were reachable the obstruction would "
                   "not exist.)")

    # ---- 5. the corpus already had it, as a THEOREM, and better -------------------------
    g5 = next(n for n in NS if n.order() == 5)
    g6 = next(n for n in NS if n.order() == 6)
    fwd = {n: g5 * n * g6 for n in NS}
    mir = {n: g5.conj() * n * g6.conj() for n in NS}
    same_set = (sorted(repr(v.q) for v in fwd.values())
                == sorted(repr(v.q) for v in mir.values()))
    pointwise = sum(1 for n in NS if fwd[n] == mir[n])
    R.note("the mirror screw g5bar.x.g6bar vs the screw g5.x.g6",
           "same IMAGE SET: %s ; agree POINTWISE on %d/120" % (same_set, pointwise))
    R.check("⛔⛔⛔ RE-DERIVATION CHECK #21: THE CORPUS ALREADY STATES THIS AS A THEOREM AND "
            "MORE STRONGLY -- Hunt Codex PART III §5: 'its sign CANNOT BE SEEN FROM WITHIN: "
            "NO INTERNAL OPERATION distinguishes the world from its mirror ... a FREE Z2 "
            "TORSOR trivialized only by the arbiter's choice.' The mirror screw builds the "
            "SAME ARRANGEMENT (image set identical: %s) while differing pointwise on %d of "
            "120 -- total and uniform handedness whose sign is invisible from inside"
            % (same_set, 120 - pointwise),
            same_set and pointwise < 120,
            fault=(not same_set), fault_must_be=False,
            detail="⇒ MY NEGATIVE IS CORRECT AND CORROBORATED, BUT IT IS NOT MY FINDING, and "
                   "the corpus's is stronger: not 'the rotations I tried are parity-"
                   "restricted' but 'NO internal operation can see the sign, in principle'. "
                   "⛔⛔ AND §4 NAMES WHY MY INSTRUMENT COULD NOT HAVE SEEN IT: 'this is why "
                   "the first draft's WITHIN-ONE-CLOCK test found no C, P, T: C and P act "
                   "BETWEEN arrangements and T is invisible to a SET-COMPARISON (it acts on "
                   "the TRAVERSAL)'. I tested one ring, comparing sets -- the corpus's own "
                   "first-draft mistake, named and corrected before I repeated it. (Control: "
                   "if the mirror built a DIFFERENT arrangement, the sign WOULD be visible "
                   "from inside and the torsor claim would fail.)")

    R.note("⚑ WHAT SURVIVES AS MINE, AND WHAT DOES NOT",
           "MINE, and not stated in the corpus in this form: (a) the two-sided tick moves 20 "
           "of 30 belt seats OFF the belt, and (b) conjugation realises exactly the EVEN "
           "rotations of Z/10, 0 of 120 odd. Those are the MECHANISM by which a "
           "within-arrangement test must fail. NOT MINE, and not provable by them: that no "
           "arrow exists -- the corpus's free-Z2-torsor theorem is that claim, and it is the "
           "corpus's. It does NOT refute the doublet rule; it names why the condition is not "
           "discharged from inside.")
    R.note("⚑ RECORDED, NOT MEASURED -- the next object to build",
           "the corpus makes the free bit CONCRETE: 'the sign of the total arbiter lean. "
           "Summed over the FOUR CLOCKS the lean is -93 -- the arbiter chose BELOW, leaning "
           "into the fold. The mirror world would read +93.' And C/P act between TEN "
           "ARRANGEMENTS (5 colour x 2 charge-conjugate, 'the decagon count, verified'). "
           "Neither the four H30 clocks nor the ten arrangements nor the -93 lean is built "
           "here. THAT is where an arrow test would have to live.")
    R.note("⚑ AND THE MIRROR AMBIGUITY DOES NOT NEED THE ARROW",
           "pf/polarring.py showed 4:8 vs 8:4 is selected by WHICH SNARE IS EXCLUDED. The "
           "arrow is needed for up-vs-down INSIDE a hexad (isospin) -- a different question, "
           "and it remains OPEN.")
    R.note("⛔ NO MAGNETISM, NO ELECTRIC CHARGE, NO RTL, NO SILICON",
           "F14's Q = T3 + Y is mass-founded and ENGINE RULE 2 closes that route; exact "
           "Z[phi] arithmetic and integer counting only")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
