#!/usr/bin/env python3
"""necklace.py -- THE NECKLACE THEOREM, CONFIRMED IN FULL, INCLUDING THE CORPUS'S OWN
REFUTATION OF ITS RIVAL. The last gap in the charge-sector chain is closed.

CO 112300Z: "we should be doing charge, and magnetism, and forces."

=== THE CORPUS'S CLAIM, VERBATIM ===
The_Silence_the_Braid_the_Necklace_and_the_Gates, section 3 (THE NECKLACE THEOREM, exact):
    "The quark hexad IS six seats of the fiber's polar decagon (6 private + 4 shared per
     ring, as Belt-Complete counted). On a decagon, currency is circle-distance (+-1 step =
     major phi/2; +-2, +-3 = minor 1/(2phi); +-4 = major; 5 = antipode), so the measured
     signatures -- FOUR SEATS AT {MAJ 2, min 2}, TWO AT {min 4} -- fingerprint the seating
     pattern uniquely: THE NECKLACE IS P P S P S . P P S P S. (The rival P P P S S predicts
     a {MAJ 4} seat; NONE EXISTS; REFUTED.)"

=== HOW THE BEAD ORDER IS RECOVERED -- THE SIGN IS THE WHOLE TRICK ===
pf/polarring.py built the ring as a SET. The corpus's claim is about the cyclic ORDER, which
pf/polarring.py explicitly left untested. The order comes free from the SIGNED currency:
    circle-distance +-1  ->  4<p,q> = ( 0, 2)  =  +phi/2
    circle-distance +-4  ->  4<p,q> = ( 0,-2)  =  -phi/2
Both are "major" UNSIGNED, which is why pf/hexad.py's unsigned convention could not see the
order. SIGNED, they separate, and MEASURED: inside every ring the +phi/2 relation is EXACTLY
2-REGULAR (degree census {2: 10}) and its walk closes into a single 10-cycle.
⇒ THE DECAGON'S BEAD ORDER *IS* THE +phi/2 CYCLE. Nothing is imposed.

=== ⚑⚑⚑ THE NECKLACE READS P P S P S . P P S P S, UP TO ROTATION ===
Labelling each bead P (private to this ring) or S (shared with the other two rings of its
triple), in the 4:8 configuration (dark/baryonic snare excluded -- pf/polarring.py showed
that is what selects the corpus's 4 major : 8 minor):
    ring0   S P S P P S P S P P      P=6  S=4
    ring1   S P P S P S P P S P      P=6  S=4
    ring4   P S P P S P S P P S      P=6  S=4
all three are CYCLIC ROTATIONS of  P P S P S . P P S P S.  The 6+4 split is the corpus's
"6 private + 4 shared per ring", and the pattern is PERIOD 5 REPEATED TWICE -- which is why
the corpus can call the paired classes "mirror twins distinguishable only by circle
orientation".

=== ⚑⚑⚑ AND THE SIGNATURES CONFIRM, WITH THE CORPUS'S OWN CONTROL FIRING ===
Each private seat's currency signature to the other five seats of its quark hexad, over ALL
10 triples of the 4:8 configuration (180 private seats = 10 x 3 hexads x 6 seats):
    {MAJ 2, min 2, ant 1}   x120   = 4.0 per hexad   <- corpus: "FOUR seats at {MAJ 2, min 2}"
    {min 4, ant 1}          x60    = 2.0 per hexad   <- corpus: "TWO at {min 4}"
    {MAJ 4, ...}            x0     of 180            <- THE RIVAL'S PREDICTION
⇒ "The rival P P P S S predicts a {MAJ 4} seat; NONE EXISTS; REFUTED." CONFIRMED: zero of
  180 private seats read MAJ 4. The corpus's refutation of its own rival is reproduced, and
  it is a REAL control -- it is the one reading that would have falsified the seating.

=== WHAT THIS COMPLETES ===
The charge-sector chain is now closed end to end, every link measured and gated:
  pf/currency.py   the three currencies ARE the three prime factors of the tick's order
                   30 = 2.3.5; +-1/2 is the Z/3 tone and is PHI-FREE; `order | 30` is
                   exactly the predicate for carrying currency; quark charge is RELATIVE
                   because 4 does not divide 30
  pf/polarring.py  a ring is DEFINED by refusing +-1/2 and zero, and the decagon FOLLOWS;
                   6 rings, each seat in 2, overlaps all exactly 2; reproduces "dark 6 /
                   private 18 / shared 6"; SELECTS the 4:8 by excluding the baryonic snare
  pf/necklace.py   the bead ORDER is the +phi/2 cycle; the necklace is P P S P S . P P S P S;
                   the signatures are 4 x {MAJ 2, min 2} + 2 x {min 4}; the rival is REFUTED
⛔ STILL REFUTED, and this file does not rescue it: the corpus's "+-1/2 ... APPEARING ONLY AT
  THE QUARK-SNARE SEAM". pf/polarring.py measured (24,24,24,48,0) on the corpus's OWN hexads
  -- snare-snare equals both seams and private-private is TWICE either. The necklace being
  right does not make the "only" right; they are separate sentences.

⛔ NO MAGNETISM IS MEASURED. The corpus calls the seam "flagged for the EM hunt"; a hunt is
  an open item, not a result.
⛔ NO ELECTRIC CHARGE. F14's Q = T3 + Y is mass-founded; ENGINE RULE 2 closes that route.
⛔ The DOUBLET RULE (up-type from down-type as "the CHIRAL COLOUR ORDERING -- leading versus
  trailing under the flow orientation") is NOT tested here. The corpus itself grades it
  "CONDITIONAL on the arrow supplying the orientation -- the hand lives in the tick". The
  bead order measured here is a cycle with no preferred direction; nothing in this file
  supplies the hand. NOT CLAIMED.
⛔ No RTL, no datapath, NO SILICON. Exact Z[phi] overlaps and integer counting only.
"""
import itertools
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier                                       # noqa: E402
from pf.gate import Registry                                         # noqa: E402
from pf.polarring import belt_seats, hexad_kind, polar_rings         # noqa: E402

__all__ = ["bead_cycle", "necklace_pattern", "seat_signature"]

PLUS = (0, 2)         # circle-distance +-1 : +phi/2
MINUS = (0, -2)       # circle-distance +-4 : -phi/2  -- SAME unsigned currency, opposite sign
MAJ = {PLUS, MINUS}
MIN = {(-2, 2), (2, -2)}
ANT = {(-4, 0)}


def bead_cycle(ring, K):
    """The decagon's cyclic order, recovered as the +phi/2 cycle. Nothing imposed.

    Returns None if the walk does not close -- which is a FAILURE, not a fallback.
    """
    adj = {a: [b for b in ring if K[a][b] == PLUS] for a in ring}
    if any(len(v) != 2 for v in adj.values()):
        return None
    start = ring[0]
    out, prev, cur = [start], None, start
    while len(out) < len(ring):
        nxt = [x for x in adj[cur] if x != prev]
        if not nxt:
            return None
        prev, cur = cur, nxt[0]
        out.append(cur)
    return out if start in adj[cur] else None


def necklace_pattern(cyc, private):
    return "".join("P" if s in private else "S" for s in cyc)


def rotations(s):
    return {s[i:] + s[:i] for i in range(len(s))}


def seat_signature(s, H, K):
    c = Counter()
    for t in H:
        if t == s:
            continue
        k = K[s][t]
        c["MAJ" if k in MAJ else "min" if k in MIN else "ant" if k in ANT else "oth"] += 1
    return tuple(sorted(c.items()))


def main():
    R = Registry("PF_NECKLACE")
    NS = carrier()
    belt = belt_seats(NS)
    rings, K = polar_rings(belt)

    # ---- 1. the sign recovers the bead order --------------------------------------------
    degs = [Counter(sum(1 for b in r if K[a][b] == PLUS) for a in r) for r in rings]
    cycles = [bead_cycle(sorted(r), K) for r in rings]
    R.note("inside each ring, +phi/2 degree census", [dict(d) for d in degs[:2]])
    R.check("⚑⚑⚑ THE BEAD ORDER IS THE +phi/2 CYCLE, AND THE SIGN IS THE WHOLE TRICK: "
            "circle-distance +-1 reads (0,2) and +-4 reads (0,-2) -- the SAME currency "
            "unsigned, which is why an unsigned census cannot see the order. Signed, the "
            "+phi/2 relation is EXACTLY 2-regular inside every ring and closes into a "
            "single 10-cycle",
            all(dict(d) == {2: 10} for d in degs)
            and all(c is not None and len(set(c)) == 10 for c in cycles),
            fault=any(c is None for c in cycles), fault_must_be=False,
            detail="%d rings, all degree {2: 10}, all closing. Nothing imposed -- "
                   "pf/polarring.py built the ring as a SET and left the ORDER untested; "
                   "this is where it comes from. (Control: a non-closing walk would mean "
                   "the ring is not a decagon.)" % len(rings))

    # ---- 2/3. the necklace and its signatures, in the 4:8 configuration ------------------
    target = rotations("PPSPSPPSPS")
    pats, sigs, maj4, nseat = Counter(), Counter(), 0, 0
    triples = 0
    for a, b, c in itertools.combinations(range(len(rings)), 3):
        A, B, C = set(rings[a]), set(rings[b]), set(rings[c])
        if len(A | B | C) != 24:
            continue
        if hexad_kind(belt, sorted(set(range(30)) - (A | B | C))) != "DARK":
            continue            # the 4:8 configuration only -- polarring.py showed why
        triples += 1
        for X, Y, Z in ((A, B, C), (B, A, C), (C, A, B)):
            priv = X - (Y | Z)
            cyc = bead_cycle(sorted(X), K)
            pats[necklace_pattern(cyc, priv)] += 1
            H = sorted(priv)
            for s in H:
                g = seat_signature(s, H, K)
                sigs[g] += 1
                nseat += 1
                if dict(g).get("MAJ") == 4:
                    maj4 += 1
    R.note("bead patterns found (4:8 configuration)", dict(pats))
    R.check("⚑⚑⚑ THE NECKLACE IS P P S P S . P P S P S, up to rotation -- every ring in "
            "every one of the %d 4:8 triples, and the split is 6 P + 4 S, the corpus's "
            "'6 private + 4 shared per ring'" % triples,
            triples == 10 and len(pats) > 0
            and all(p in target and p.count("P") == 6 and p.count("S") == 4
                    for p in pats),
            fault=any(p not in target for p in pats), fault_must_be=False,
            detail="patterns %s, all rotations of PPSPS.PPSPS. The pattern is PERIOD 5 "
                   "REPEATED TWICE, which is why the corpus calls the paired classes "
                   "'mirror twins distinguishable only by circle orientation'. (Control: a "
                   "pattern outside the rotation class would refute the seating.)"
                   % sorted(pats))

    per = nseat / 6 if nseat else 0
    s22 = sigs.get((("MAJ", 2), ("ant", 1), ("min", 2)), 0)
    s04 = sigs.get((("ant", 1), ("min", 4)), 0)
    R.note("private-seat signatures over %d seats" % nseat,
           {str(dict(g)): v for g, v in sigs.most_common()})
    R.check("⚑⚑ THE SIGNATURES CONFIRM: FOUR seats at {MAJ 2, min 2} and TWO at {min 4}, "
            "per hexad, exactly",
            nseat == 180 and s22 == 120 and s04 == 60
            and abs(s22 / per - 4.0) < 1e-12 and abs(s04 / per - 2.0) < 1e-12,
            fault=(s22 == 0), fault_must_be=False,
            detail="180 private seats = 10 triples x 3 hexads x 6 seats; {MAJ 2, min 2} "
                   "x%d = %.1f per hexad, {min 4} x%d = %.1f per hexad. EXACT COUNTS."
                   % (s22, s22 / per, s04, s04 / per))

    R.check("⛔⛔⛔ THE CORPUS'S OWN CONTROL FIRES AND ITS RIVAL IS REFUTED: 'the rival "
            "P P P S S predicts a {MAJ 4} seat; NONE EXISTS' -- ZERO of %d private seats "
            "read MAJ 4" % nseat,
            maj4 == 0 and nseat == 180,
            fault=(maj4 > 0), fault_must_be=False,
            detail="This is a REAL control, not decoration: {MAJ 4} is precisely the reading "
                   "that would have falsified the P P S P S seating, and the corpus named it "
                   "in advance. It reads 0/180.")

    R.note("⛔ STILL REFUTED, and this file does NOT rescue it",
           "the corpus's '+-1/2 ... APPEARING ONLY AT THE QUARK-SNARE SEAM'. "
           "pf/polarring.py measured (24,24,24,48,0) on the corpus's OWN hexads: "
           "snare-snare EQUALS both seams and private-private is TWICE either. The "
           "necklace being right does not make the 'only' right -- separate sentences.")
    R.note("⛔ THE DOUBLET RULE IS NOT TESTED",
           "up-type from down-type as 'the CHIRAL COLOUR ORDERING -- leading versus "
           "trailing under the flow orientation'. The corpus grades it CONDITIONAL on the "
           "arrow: 'the hand lives in the tick'. The cycle measured here has NO preferred "
           "direction and nothing in this file supplies one. NOT CLAIMED.")
    R.note("⛔ NO MAGNETISM, NO ELECTRIC CHARGE",
           "the seam is 'flagged for the EM hunt' -- an open item. F14's Q = T3 + Y is "
           "mass-founded and ENGINE RULE 2 closes that route.")
    R.note("⛔ NO RTL, NO DATAPATH, NO SILICON", "exact Z[phi] overlaps, integer counting")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
