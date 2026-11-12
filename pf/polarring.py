#!/usr/bin/env python3
"""polarring.py -- THE CORPUS'S OWN CONSTRUCTION, BUILT. It closes two gaps I had flagged
as open, confirms its belt decomposition exactly, SELECTS the 4:8 inventory that pf/hexad.py
could not -- and leaves the corpus's "ONLY at the quark-snare seam" refuted with no fork left.

CO 112300Z: "we should be doing charge, and magnetism, and forces."

=== WHAT A POLAR RING IS, AND WHY THE DEFINITION IS THE RESULT ===
The corpus derives the quark hexad from "the fiber's POLAR DECAGON" and "the three colour
fibers' POLAR RINGS (10/10/10)", a construction pf/hexad.py and pf/seam.py BOTH flagged as
not built. It is built here, and the definition needed is startlingly thin:

    A POLAR RING IS A 10-SEAT SUBSET OF THE BELT CONTAINING NO PAIR AT THE THIRD CURRENCY
    (+-1/2) AND NO PAIR AT ZERO OVERLAP.

That is all. No decagon is imposed. MEASURED: exactly SIX such subsets exist, and ALL SIX
automatically carry the decagon census {major 20, minor 20, antipode 5} over their 45 pairs
-- i.e. refusing the hypercharge tone FORCES the decagon. ⇒ A RING IS DEFINED BY THE CURRENCY
IT REFUSES, and its geometry follows. (pf/currency.py: +-1/2 is the Z/3 triality currency,
phi-free, b-limb exactly 0.)

=== THE UNIFORM STRUCTURE, EXACT ===
    polar rings                  : exactly 6
    each belt seat lies in       : exactly 2 of them   (6 x 10 = 60 = 2 x 30)
    every pairwise ring overlap  : exactly 2 seats     (uniform, no exceptions)
    ring-triples with union 24   : 20 of 20            (ALL of them)
    the 6 seats a triple excludes: ALWAYS a snare      (10 DARK + 10 SHARED, never a quark)

=== ⚑⚑⚑ IT REPRODUCES THE CORPUS'S BELT SENTENCE EXACTLY ===
The corpus: "the 30-seat order-4 belt ... splits as DARK 6 / PRIVATE 18 / SHARED 6".
MEASURED, over all 20 ring-triples, with no exceptions and nothing fitted:
    x10   excluded = SHARED   overlap = DARK     privates = 3 x MIRROR(8:4)
    x10   excluded = DARK     overlap = SHARED   privates = 3 x QUARK(4:8)
18 private + 6 + 6 = 30. BOTH snares appear -- one as the excluded set, one as the
pairwise-overlap set -- and the three private hexads of a triple ALWAYS AGREE, which is the
corpus's "colour cycles the three private hexads exactly."

=== ⚑⚑⚑ AND IT SELECTS THE 4:8 INVENTORY, WHICH pf/hexad.py COULD NOT ===
pf/hexad.py found that "4 major : 8 minor" has an EQUALLY POPULATED MIRROR (8:4, x30 each)
and concluded "'4 major : 8 minor' IS ONE OF A SYMMETRIC PAIR, NOT A UNIQUE SIGNATURE." That
stands for its broader enumeration. But under the corpus's OWN construction the mirror is
NOT free: it is LOCKED TO WHICH SNARE IS EXCLUDED. Excluding the DARK (baryonic) snare gives
the corpus's stated 4:8 in all three privates, every time. ⇒ Which cross-locks with the
corpus's own "the isolated pair is ORTHOGONAL to the dark hexad -- NO DIRECT CHANNEL TO THE
BARYONIC SNARE". The selection mechanism I said was missing is the exclusion of the baryonic
snare. THE MIRROR AMBIGUITY IS CLOSED.

=== ⛔⛔⛔ BUT THE "ONLY" IS STILL REFUTED, AND NOW THERE IS NO FORK LEFT ===
pf/seam.py refuted "the third currency +-1/2 ... APPEARING ONLY AT THE QUARK-SNARE SEAM" but
had to leave a fork open: its hexads were identified by CENSUS, not by the corpus's polar
rings, so the corpus might have meant a different object. THAT FORK IS NOW CLOSED -- these
ARE the corpus's hexads, built by its own construction -- and the refutation survives it.
MEASURED over all 10 triples of the 4:8 configuration, identical in every one:
    quark-DARK   (baryonic seam)      24
    quark-SHARED (mesonic seam)       24
    DARK-SHARED  (snare-snare)        24   <- NOT a quark seam, yet EQUAL to both seams
    QUARK-QUARK  (private-private)    48   <- NOT a seam at all, TWICE the seam count
    WITHIN a quark hexad               0
⇒ +-1/2 is not seam-specific. It is the CROSS-HEXAD currency: exactly zero inside a hexad,
  and largest between the private hexads. WHAT YOU PAY TO LEAVE A HEXAD.
⚑ And (24,24,24,48) is EXACTLY pf/seam.py's x10 "fully symmetric" MINORITY sub-family -- so
  that file's two families are now identified: the 10 are the corpus's, the 30 are not.

⛔ NO MAGNETISM IS MEASURED. The corpus calls this "the EM hunt"; a hunt is an open item.
⛔ NO ELECTRIC CHARGE. F14's Q = T3 + Y is mass-founded; ENGINE RULE 2 closes that route.
⛔ The NECKLACE SEATING ITSELF (P P S P S . P P S P S) is still NOT tested: that is a
  statement about the ORDER of beads around the ring, and the corpus's own control for it
  ("the rival P P P S S predicts a {MAJ 4} seat; none exists") needs the bead ORDER, not the
  seat SET. The set is now built; the cyclic order is not. NOT CLAIMED.
⛔ No RTL, no datapath, NO SILICON. Exact Z[phi] overlaps and integer counting only.
"""
import itertools
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier                                       # noqa: E402
from pf.gate import Registry                                         # noqa: E402
from pf.hexad import overlap_label                                   # noqa: E402

__all__ = ["polar_rings", "belt_seats", "hexad_kind", "THIRD", "ZERO"]

THIRD = {(2, 0), (-2, 0)}        # the third currency +-1/2, phi-free (pf/currency.py)
ZERO = {(0, 0)}
MAJOR = {(0, 2), (0, -2)}
MINOR = {(-2, 2), (2, -2)}
ANTIPODE = {(-4, 0)}


def belt_seats(NS):
    """The order-4 belt: EXACTLY the zero-currency set, since 4 does not divide 30."""
    return [n for n in NS if n.order() == 4]


def polar_rings(belt):
    """Every 10-seat subset with NO third-currency pair and NO zero-overlap pair.

    ⛔ THE DECAGON IS NOT IMPOSED. It comes out. That is the finding.
    """
    n = len(belt)
    K = [[belt[i].dot4(belt[j]) for j in range(n)] for i in range(n)]
    bad = [[(K[i][j] in THIRD or (K[i][j] in ZERO and i != j)) for j in range(n)]
           for i in range(n)]
    out = []

    def grow(start, cur):
        if len(cur) == 10:
            out.append(tuple(cur))
            return
        for v in range(start, n):
            if all(not bad[v][u] for u in cur):
                grow(v + 1, cur + [v])
    grow(0, [])
    return out, K


def hexad_kind(belt, S):
    """The corpus's OWN fingerprints. Not my labels."""
    d = dict(Counter(overlap_label(belt[a], belt[b])
                     for a, b in itertools.combinations(S, 2)))
    if d.get("phi/2") == 12 and d.get("1") == 3:
        return "DARK"
    if d.get("1/(2phi)") == 12 and d.get("1") == 3:
        return "SHARED"
    if d.get("phi/2") == 4 and d.get("1/(2phi)") == 8 and d.get("1") == 3:
        return "QUARK48"
    if d.get("phi/2") == 8 and d.get("1/(2phi)") == 4 and d.get("1") == 3:
        return "MIRROR84"
    return "other"


def main():
    R = Registry("PF_POLARRING")
    NS = carrier()
    belt = belt_seats(NS)
    rings, K = polar_rings(belt)

    # ---- 1. the definition is the result ------------------------------------------------
    cens = []
    for r in rings:
        c = Counter()
        for a, b in itertools.combinations(r, 2):
            k = K[a][b]
            c["maj" if k in MAJOR else "min" if k in MINOR
              else "ant" if k in ANTIPODE else "other"] += 1
        cens.append(c)
    R.note("polar rings found", len(rings))
    R.note("their censuses over 45 pairs", [dict(c) for c in cens[:2]])
    R.check("⚑⚑⚑ A RING IS DEFINED BY THE CURRENCY IT REFUSES, AND THE DECAGON FOLLOWS: "
            "the ONLY condition imposed is 'no +-1/2 pair and no zero-overlap pair', yet "
            "ALL %d rings carry the decagon census {major 20, minor 20, antipode 5} exactly"
            % len(rings),
            len(rings) == 6
            and all(c.get("maj") == 20 and c.get("min") == 20 and c.get("ant") == 5
                    and "other" not in c for c in cens),
            fault=(len(rings) == 0), fault_must_be=False,
            detail="No decagon is imposed anywhere in polar_rings(). Refusing the "
                   "hypercharge tone FORCES the geometry. (Control: zero rings would make "
                   "the construction vacuous.)")

    # ---- 2. the uniform incidence --------------------------------------------------------
    inc = Counter()
    for r in rings:
        for v in r:
            inc[v] += 1
    laps = sorted({len(set(rings[i]) & set(rings[j]))
                   for i in range(len(rings)) for j in range(i + 1, len(rings))})
    R.check("⚑ UNIFORM INCIDENCE: every belt seat lies in EXACTLY 2 of the 6 rings "
            "(6 x 10 = 60 = 2 x 30) and EVERY pairwise ring overlap is EXACTLY 2 seats",
            dict(Counter(inc.values())) == {2: 30} and laps == [2],
            fault=(laps != [2]), fault_must_be=False,
            detail="incidence census %s, pairwise overlaps %s. EXACT COUNTS, not a spread."
                   % (dict(Counter(inc.values())), laps))

    # ---- 3/4/5. the belt decomposition ---------------------------------------------------
    rows = Counter()
    for a, b, c in itertools.combinations(range(len(rings)), 3):
        A, B, C = set(rings[a]), set(rings[b]), set(rings[c])
        if len(A | B | C) != 24:
            continue
        out = sorted(set(range(30)) - (A | B | C))
        lap = sorted((A & B) | (A & C) | (B & C))
        privs = tuple(sorted(hexad_kind(belt, sorted(X - (Y | Z)))
                             for X, Y, Z in ((A, B, C), (B, A, C), (C, A, B))))
        rows[(hexad_kind(belt, out), len(lap), hexad_kind(belt, lap), privs)] += 1
    for k, v in rows.most_common():
        R.note("   x%-3d excluded=%-7s overlap(%d)=%-8s privates" % (v, k[0], k[1], k[2]),
               list(k[3]))

    n_triples = len(list(itertools.combinations(range(len(rings)), 3)))
    R.check("⚑⚑⚑ IT REPRODUCES THE CORPUS'S BELT SENTENCE EXACTLY -- 'the 30-seat order-4 "
            "belt splits as DARK 6 / PRIVATE 18 / SHARED 6': all %d ring-triples have union "
            "24, the excluded 6 is ALWAYS a snare, and the pairwise-overlap 6 is ALWAYS the "
            "OTHER snare" % n_triples,
            sum(rows.values()) == n_triples == 20
            and all(k[0] in ("DARK", "SHARED") and k[2] in ("DARK", "SHARED")
                    and k[0] != k[2] and k[1] == 6 for k in rows),
            fault=any(k[0] == "other" for k in rows), fault_must_be=False,
            detail="18 private + 6 + 6 = 30, nothing fitted, no exceptions. (Control: an "
                   "'other' excluded set would break the decomposition.)")

    R.check("⚑ 'COLOUR CYCLES THE THREE PRIVATE HEXADS EXACTLY': the three private hexads "
            "of a triple ALWAYS agree in kind -- never mixed, in any of the %d triples"
            % n_triples,
            all(len(set(k[3])) == 1 for k in rows),
            fault=any(len(set(k[3])) > 1 for k in rows), fault_must_be=False,
            detail="privates per triple: %s" % [list(k[3]) for k in rows])

    sel = {k[0]: k[3][0] for k in rows}
    R.check("⚑⚑⚑ THE 4:8 INVENTORY IS *SELECTED*, WHICH pf/hexad.py COULD NOT DO: the "
            "mirror is LOCKED to which snare is excluded -- excluding the DARK (baryonic) "
            "snare gives the corpus's stated 4 major : 8 minor every time",
            sel.get("DARK") == "QUARK48" and sel.get("SHARED") == "MIRROR84"
            and len(sel) == 2,
            fault=(sel.get("DARK") == sel.get("SHARED")), fault_must_be=False,
            detail="excluded DARK -> %s ; excluded SHARED -> %s. Cross-locks with the "
                   "corpus's own 'the isolated pair is ORTHOGONAL to the dark hexad -- no "
                   "direct channel to the baryonic snare'. THE MIRROR AMBIGUITY pf/hexad.py "
                   "FLAGGED IS CLOSED. (Control: if both exclusions gave the same kind, "
                   "nothing would be selected.)"
                   % (sel.get("DARK"), sel.get("SHARED")))

    # ---- 6. the refutation, now with no fork --------------------------------------------
    def nhalf(A, B):
        return sum(1 for a in A for b in B if K[a][b] in THIRD)

    seam = Counter()
    for a, b, c in itertools.combinations(range(len(rings)), 3):
        A, B, C = set(rings[a]), set(rings[b]), set(rings[c])
        if len(A | B | C) != 24:
            continue
        out = sorted(set(range(30)) - (A | B | C))
        if hexad_kind(belt, out) != "DARK":        # the corpus's 4:8 configuration only
            continue
        lap = sorted((A & B) | (A & C) | (B & C))
        Q = [sorted(X - (Y | Z)) for X, Y, Z in ((A, B, C), (B, A, C), (C, A, B))]
        seam[(sum(nhalf(q, out) for q in Q), sum(nhalf(q, lap) for q in Q),
              nhalf(out, lap),
              sum(nhalf(Q[i], Q[j]) for i in range(3) for j in range(i + 1, 3)),
              sum(nhalf(q, q) for q in Q))] += 1
    R.note("±1/2 as (quark-DARK, quark-SHARED, DARK-SHARED, QUARK-QUARK, within)",
           dict(seam))
    key = next(iter(seam))
    R.check("⛔⛔⛔ THE REFUTATION SURVIVES THE CORPUS'S OWN CONSTRUCTION, SO THE FORK "
            "pf/seam.py LEFT OPEN IS CLOSED: '+-1/2 APPEARING ONLY AT THE QUARK-SNARE SEAM' "
            "IS FALSE -- snare-snare carries 24, the SAME as both seams, and QUARK-QUARK "
            "carries 48, TWICE either seam and not a seam at all",
            len(seam) == 1 and sum(seam.values()) == 10
            and key == (24, 24, 24, 48, 0),
            fault=(key[2] == 0 and key[3] == 0), fault_must_be=False,
            detail="identical in all 10 triples of the 4:8 configuration: %s. ⇒ +-1/2 is "
                   "the CROSS-HEXAD currency -- exactly 0 inside a hexad, largest BETWEEN "
                   "the private hexads: WHAT YOU PAY TO LEAVE A HEXAD. ⚑ And (24,24,24,48) "
                   "is EXACTLY pf/seam.py's x10 'fully symmetric' MINORITY family, which "
                   "identifies its two families: the 10 are the corpus's, the 30 are not. "
                   "(Control: zero at both non-seam couplings would have confirmed the "
                   "corpus.)" % (key,))

    R.note("⛔ THE NECKLACE SEATING IS STILL NOT TESTED",
           "P P S P S . P P S P S is a statement about the ORDER of beads around the ring, "
           "and the corpus's control for it ('the rival P P P S S predicts a {MAJ 4} seat; "
           "none exists') needs the bead ORDER, not the seat SET. The SET is now built; the "
           "CYCLIC ORDER is not. NOT CLAIMED.")
    R.note("⛔ NO MAGNETISM, NO ELECTRIC CHARGE",
           "the corpus calls this 'the EM hunt' -- an open item. F14's Q = T3 + Y is "
           "mass-founded and ENGINE RULE 2 closes that route.")
    R.note("⛔ NO RTL, NO DATAPATH, NO SILICON", "exact Z[phi] overlaps, integer counting")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
