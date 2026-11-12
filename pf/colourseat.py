#!/usr/bin/env python3
"""colourseat.py -- THE Z/3 COLOUR SEATING IS A *SELECTION RULE*, AND IT PINS THE QUARK
SEATING TO ONE OBJECT PER HANDEDNESS. Cross-repo lock with Kevin's Maths-8 container 31.

CO 112300Z: "we should be doing charge, and magnetism, and forces" + "keep reading, check the
repos too, native."

=== ⚠⚠ A FLAG FROM KEVIN'S REPO THAT MUST BE RECORDED BEFORE ANY OF THIS IS USED ===
Maths-8 `floor/lean_M5/derivations/31-color-seating/derivation.py` header, verbatim:
    "Going to the clues (PrimeFramework_BeltComplete_QuarkSeating.docx -- DANGER-ZONE
     material, THE 'QUARK SEATING' THAT CAUSED THE RESTART; mined as a LEAD ONLY, criterion
     not literals) ... CS.4 the full su(3) ADJOINT (8 gluons) natively; THE QUARK SEATING /
     MASS MAP (DANGER ZONE, A LEAD TO RE-DERIVE COLD IF PURSUED, NOT IMPORTED)"
⛔ THE QUARK SEATING IS FLAGGED AS THE MATERIAL THAT CAUSED A RESTART. pf/polarring.py,
  pf/necklace.py and this file are all quark-seating work. They are derived COLD from the 120
  vertices with firing controls and nothing is imported from that document -- which is exactly
  the discipline Kevin prescribes ("re-derive cold if pursued") -- but THE FLAG IS REAL AND IT
  IS RECORDED HERE RATHER THAN LEFT IN HIS REPO WHERE I WOULD NOT SEE IT AGAIN.

=== KEVIN'S CS.1, REPRODUCED COLD -- TWO REPOS, TWO ROUTES, SAME NUMBERS ===
His claim: "an order-3 element of 2I forces a Z/3 COLOUR SEATING. g3 has order 3; conjugation
by it has order EXACTLY 3, partitioning 2I into fixed points (the centralizer) + 3-cycles --
6 + 38 exactly. Every non-centralizing element sits in a 3-cycle = three colour positions
cyclically permuted. The three colours = the order of g3 = 3, FORCED."
MEASURED here independently: cycle structure on 2I = {1: 6, 3: 38}; 6 + 3.38 = 120. CONFIRMED.

=== ⚑⚑⚑ THE CONNECTION KEVIN DOES NOT MAKE, AND IT IS THE SELECTION MECHANISM ===
pf/polarring.py found SIX polar rings and TWENTY ring-triples, each triple reproducing the
corpus's "dark 6 / private 18 / shared 6" -- but could not say WHICH triple the corpus means.
MEASURED: conjugation by g3 permutes the six rings as [4,5,0,1,2,3] -- TWO 3-CYCLES, orbits
[0,2,4] and [1,3,5]. And BOTH ORBITS ARE THEMSELVES VALID RING-TRIPLES (union 24):
    orbit [1,3,5]   union 24   excluded = DARK     privates = 3 x QUARK(4:8)   <- the corpus's
    orbit [0,2,4]   union 24   excluded = SHARED   privates = 3 x MIRROR(8:4)
    of the 20 ring-triples, COLOUR ORBITS: exactly 2 -- one per handedness.
⇒⇒ "COLOUR CYCLES THE THREE PRIVATE HEXADS EXACTLY" IS NOT A DESCRIPTION, IT IS A SELECTION
   RULE. It picks out the unique colour-coherent triple of each handedness from the twenty.

=== THE FUNNEL, CLOSED ===
    1,401,400   partitions of the 15 belt pairs into five hexads
           40   match the corpus's own census fingerprints      (pf/seam.py)
           20   ring-triples from the six polar rings            (pf/polarring.py)
            2   are colour orbits -- one per handedness          (HERE)
            1   is the corpus's 4:8 quark seating                (orbit [1,3,5])
The residual is a single Z/2, and that is EXACTLY the corpus's own free parity bit:
The_Hunt_Codex PART III §5 -- "handedness exists, is total and uniform, and ITS SIGN IS A FREE
Z2 TORSOR trivialized only by the arbiter's choice ... no internal operation distinguishes the
world from its mirror." pf/doublet.py verified that directly: the mirror screw builds the SAME
image set while differing POINTWISE ON ALL 120.
⇒ SO THE QUARK SEATING IS DETERMINED UP TO EXACTLY THE ONE BIT THE CORPUS PROVES CANNOT BE
  DETERMINED FROM INSIDE. Nothing is left dangling; the last freedom is a named theorem.

⛔ NOT CLAIMED: that this is the corpus's own route. It derives the seating from polar rings
  and colour fibers; I derive the rings from a currency refusal (pf/polarring.py) and the
  selection from Kevin's Z/3. Same object, different road -- and the agreement is the evidence.
⛔ STILL REFUTED and untouched by this: "+-1/2 appearing ONLY at the quark-snare seam"
  (pf/polarring.py measured 24,24,24,48,0 on these very hexads).
⛔ NO MAGNETISM, NO ELECTRIC CHARGE (F14's Q = T3 + Y is mass-founded; ENGINE RULE 2).
⛔ No RTL, no datapath, NO SILICON. Exact Z[phi] arithmetic and integer counting only.
"""
import itertools
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier                                       # noqa: E402
from pf.gate import Registry                                         # noqa: E402
from pf.polarring import belt_seats, hexad_kind, polar_rings         # noqa: E402

__all__ = ["colour_seating", "ring_orbits"]


def colour_seating(NS, g3):
    """Conjugation by an order-3 element, as a permutation of 2I. Kevin's CS.1."""
    perm = {n: g3 * n * g3.conj() for n in NS}
    seen, cyc = set(), Counter()
    for n in NS:
        if n in seen:
            continue
        L, c = 0, n
        while c not in seen:
            seen.add(c)
            c = perm[c]
            L += 1
        cyc[L] += 1
    return perm, cyc


def ring_orbits(rings, cj):
    """How the colour seating permutes the six polar rings, and its orbits."""
    RS = [frozenset(r) for r in rings]
    pm = [RS.index(frozenset(cj[i] for i in r)) for r in rings]
    orbs, seen = [], set()
    for i in range(len(rings)):
        if i in seen:
            continue
        o, c = [], i
        while c not in seen:
            seen.add(c)
            o.append(c)
            c = pm[c]
        orbs.append(sorted(o))
    return pm, orbs


def main():
    R = Registry("PF_COLOURSEAT")
    NS = carrier()
    belt = belt_seats(NS)
    rings, K = polar_rings(belt)
    IDX = {n: i for i, n in enumerate(belt)}
    g3 = next(n for n in NS if n.order() == 3)

    # ---- 1. Kevin's CS.1, cold ----------------------------------------------------------
    _, cyc = colour_seating(NS, g3)
    R.note("cycle structure of conjugation by g3 on 2I", dict(cyc))
    R.check("⚑⚑ KEVIN'S CS.1 REPRODUCED COLD, TWO REPOS AND TWO ROUTES: conjugation by an "
            "order-3 element of 2I has order EXACTLY 3 and partitions the carrier as "
            "'6 + 38 exactly' -- 6 centralizer fixed points plus 38 three-cycles",
            dict(cyc) == {1: 6, 3: 38}
            and cyc[1] + 3 * cyc[3] == 120,
            fault=(dict(cyc) == {1: 120}), fault_must_be=False,
            detail="6 + 3x38 = 120. Maths-8 container 31 states it; this derives it "
                   "independently on the 120 vertices. (Control: an all-fixed permutation "
                   "would mean conjugation is trivial and there is no seating.)")

    # ---- 2. the colour seating permutes the rings in two 3-cycles ------------------------
    cj = {i: IDX[g3 * belt[i] * g3.conj()] for i in range(len(belt))}
    pm, orbs = ring_orbits(rings, cj)
    R.note("colour action on the six rings", "%s -> orbits %s" % (pm, orbs))
    R.check("⚑⚑⚑ THE COLOUR SEATING PERMUTES THE SIX POLAR RINGS AS TWO 3-CYCLES -- which "
            "is the MECHANISM for the corpus's 'colour cycles the three private hexads "
            "exactly'",
            len(orbs) == 2 and all(len(o) == 3 for o in orbs)
            and sorted(x for o in orbs for x in o) == list(range(6)),
            fault=(len(orbs) == 6), fault_must_be=False,
            detail="orbits %s. pf/doublet.py measured that order-3 conjugation fixes 0 of 6 "
                   "rings setwise -- this is what it does instead. (Control: six singleton "
                   "orbits would mean colour does not move the rings at all.)" % orbs)

    # ---- 3. both orbits ARE ring-triples, and they are the two configurations -----------
    info = {}
    for o in orbs:
        A, B, C = [set(rings[i]) for i in o]
        u = A | B | C
        if len(u) != 24:
            info[tuple(o)] = ("union %d" % len(u), None, None)
            continue
        out = sorted(set(range(len(belt))) - u)
        lap = sorted((A & B) | (A & C) | (B & C))
        privs = sorted(hexad_kind(belt, sorted(X - (Y | Z)))
                       for X, Y, Z in ((A, B, C), (B, A, C), (C, A, B)))
        info[tuple(o)] = (hexad_kind(belt, out), hexad_kind(belt, lap), privs)
    for k, v in info.items():
        R.note("   orbit %s" % list(k), "excluded=%s overlap=%s privates=%s" % v)

    tri = [t for t in itertools.combinations(range(len(rings)), 3)
           if len({x for i in t for x in rings[i]}) == 24]
    norb = sum(1 for t in tri if sorted(t) in orbs)
    kinds = {v[0]: v[2][0] for v in info.values() if v[2]}
    R.check("⚑⚑⚑ BOTH COLOUR ORBITS ARE THEMSELVES VALID RING-TRIPLES, AND THEY ARE THE TWO "
            "CONFIGURATIONS -- excluding DARK gives 3 x QUARK(4:8), excluding SHARED gives "
            "3 x MIRROR(8:4); and of the %d ring-triples EXACTLY %d are colour orbits, one "
            "per handedness" % (len(tri), norb),
            len(tri) == 20 and norb == 2
            and kinds.get("DARK") == "QUARK48" and kinds.get("SHARED") == "MIRROR84"
            and all(len(set(v[2])) == 1 for v in info.values() if v[2]),
            fault=(norb == len(tri)), fault_must_be=False,
            detail="⇒ 'COLOUR CYCLES THE THREE PRIVATE HEXADS EXACTLY' IS A SELECTION RULE, "
                   "NOT A DESCRIPTION: it picks the unique colour-coherent triple of each "
                   "handedness out of twenty. (Control: if every triple were a colour orbit, "
                   "colour would select nothing.)")

    # ---- 4. the funnel, and what the last freedom is -------------------------------------
    R.check("⚑⚑⚑ THE FUNNEL CLOSES TO ONE OBJECT PER HANDEDNESS: 1,401,400 belt partitions "
            "-> 40 census-matching -> 20 ring-triples -> 2 colour orbits -> 1 is the "
            "corpus's 4:8 quark seating, and the residual is a single Z/2",
            norb == 2 and len([v for v in info.values() if v[2] and v[2][0] == "QUARK48"]) == 1,
            fault=(norb != 2), fault_must_be=False,
            detail="And that residual Z/2 is EXACTLY the corpus's own free parity bit: "
                   "Hunt Codex PART III §5 -- 'handedness ... ITS SIGN IS A FREE Z2 TORSOR "
                   "trivialized only by the arbiter's choice ... no internal operation "
                   "distinguishes the world from its mirror'. pf/doublet.py verified it: the "
                   "mirror screw builds the SAME image set while differing POINTWISE ON ALL "
                   "120. ⇒ THE QUARK SEATING IS DETERMINED UP TO EXACTLY THE ONE BIT THE "
                   "CORPUS PROVES CANNOT BE DETERMINED FROM INSIDE.")

    R.note("⚠⚠ A FLAG FROM KEVIN'S REPO, RECORDED HERE SO IT IS NOT LOST",
           "Maths-8 container 31 calls PrimeFramework_BeltComplete_QuarkSeating.docx "
           "'DANGER-ZONE material, THE QUARK SEATING THAT CAUSED THE RESTART ... a LEAD TO "
           "RE-DERIVE COLD IF PURSUED, NOT IMPORTED'. pf/polarring.py, pf/necklace.py and "
           "this file are all quark-seating work. They are derived COLD from the 120 vertices "
           "with firing controls and import nothing from that document -- the discipline he "
           "prescribes -- but the flag is real and it is now in MY repo, not only his.")
    R.note("⛔ NOT CLAIMED",
           "that this is the corpus's own route. It derives the seating from polar rings and "
           "colour fibers; I derive the rings from a CURRENCY REFUSAL and the selection from "
           "Kevin's Z/3. Same object, different road -- the agreement is the evidence.")
    R.note("⛔ STILL REFUTED and untouched by this",
           "'+-1/2 appearing ONLY at the quark-snare seam' -- pf/polarring.py measured "
           "(24,24,24,48,0) on these very hexads.")
    R.note("⛔ NO MAGNETISM, NO ELECTRIC CHARGE, NO RTL, NO SILICON",
           "F14's Q = T3 + Y is mass-founded and ENGINE RULE 2 closes that route")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
