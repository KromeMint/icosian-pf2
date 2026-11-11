#!/usr/bin/env python3
"""seam.py -- THE EM HUNT'S FIRST MEASUREMENT, AND IT REFUTES THE CORPUS'S "ONLY".

CO 112300Z: "we should be doing charge, and magnetism, and forces" + "we have our own forces
and carriers of charge."

⛔⛔⛔ THE RESULT THAT CONTRADICTS THE CORPUS, FIRST, BECAUSE THAT IS THE RULE.
The_Silence_the_Braid_the_Necklace_and_the_Gates, section 3, says of the third currency:
    "...across all three currencies -- including the third currency +-1/2, the order-6
     hypercharge tone, APPEARING ONLY AT THE QUARK-SNARE SEAM (flagged for the EM hunt)."
MEASURED, over ALL 40 belt partitions that match the corpus's own stated fingerprints:
    +-1/2 at QUARK-DARK   (baryonic seam)      32 or 24   -- present, as claimed
    +-1/2 at QUARK-SHARED (mesonic seam)       32 or 24   -- present, as claimed
    +-1/2 at DARK-SHARED  (snare-snare)        16 or 24   -- PRESENT IN 40 OF 40 ⛔
    +-1/2 at QUARK-QUARK  (private-private)    40 or 48   -- PRESENT IN 40 OF 40 ⛔
    +-1/2 WITHIN any hexad                     0 of 75    -- ZERO IN 40 OF 40
⇒ "ONLY at the quark-snare seam" IS FALSE AS WRITTEN. +-1/2 appears at EVERY cross-hexad
  coupling, and QUARK-QUARK carries MORE of it than either seam does.
⇒ WHAT SURVIVES IS SIMPLER AND STRONGER: +-1/2 IS THE CROSS-HEXAD CURRENCY. It is EXACTLY
  ZERO inside every hexad and nonzero across every pair of them. The hypercharge tone is
  what you pay to leave a hexad, not a feature of one particular seam.

⚠ THE CAVEAT THAT COULD STILL SAVE THE CORPUS, STATED BEFORE THE CLAIM IS LEANED ON:
  my hexads are identified BY CENSUS, not by the corpus's construction, which selects them
  from "the three colour fibers' POLAR RINGS (10/10/10)" -- a construction not built here or
  in pf/hexad.py (which flags the same gap). So:
    · if the corpus's hexads are among these 40, the "only" is REFUTED -- it fails for all 40
    · if they are NOT among these 40, then the corpus's own stated fingerprints
      ({phi/2 x12, 1 x3}, {1/(2phi) x12, 1 x3}, {phi/2 x4, 1/(2phi) x8, 1 x3}) do not match
      its own hexads, which is a different defect, not a rescue
  I cannot close that fork without the polar rings. IT IS NOT CLOSED AND I AM NOT CLAIMING IT.

=== WHAT ELSE THIS ESTABLISHES ===
THE CORPUS'S BELT DECOMPOSITION IS REAL AND RARE. Its "dark 6 / private 18 / shared 6" sums
to 30 = the whole belt, i.e. the 15 antipodal pairs partition into FIVE hexads of three. Of
the 1,401,400 such partitions, EXACTLY 40 give 1 DARK + 3 QUARK(4:8) + 1 SHARED -- 1 in
35,035. A description that rare is a structure, not loose wording.
TWO SUB-FAMILIES, not one: 30 partitions read (quark-dark, quark-shared, dark-shared,
quark-quark) = (32,32,16,40) and 10 read (24,24,24,48). The second is the fully symmetric
one. The corpus does not mention a split.

⛔ NO MAGNETISM IS MEASURED. The corpus calls this "the EM hunt" -- a hunt is an open item.
  Nothing here is a magnetic claim, and no electric charge is computed (F14's Q = T3 + Y is
  mass-founded; ENGINE RULE 2 closes that route).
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

__all__ = ["belt_pairs", "partitions", "hexad_kind"]


def belt_pairs(NS):
    """The 30-seat order-4 belt as 15 antipodal pairs. The belt is EXACTLY the zero-currency
    set (pf/currency.py: 4 does not divide 30), which is why charge here is relative.

    ⛔ THIS FUNCTION'S FIRST VERSION ITERATED ALL 120 NODES instead of filtering to order 4,
      so it returned 60 pairs and the corpus-pattern count collapsed from 40 to 0. MY OWN
      FIRST GATE (len(P) == 15) CAUGHT IT and the suite exited rc=1 -- which is the only
      reason I did not report "0 of 1,401,400" as a refutation of my own refutation.
      A zero from a broken instrument looks exactly like a zero from the data.
    """
    belt = [n for n in NS if n.order() == 4]
    seen, P = set(), []
    for n in belt:
        if n in seen:
            continue
        P.append((n, n.neg()))
        seen |= {n, n.neg()}
    return P


def hexad_kind(P, tri):
    """The corpus's OWN fingerprints, used as the identification -- not my labels."""
    H = [x for i in tri for x in P[i]]
    d = dict(Counter(overlap_label(a, b) for a, b in itertools.combinations(H, 2)))
    if d.get("phi/2") == 12 and d.get("1") == 3:
        return "DARK"                     # baryonic snare, golden-major pure
    if d.get("1/(2phi)") == 12 and d.get("1") == 3:
        return "SHARED"                   # mesonic snare, golden-minor pure
    if d.get("phi/2") == 4 and d.get("1/(2phi)") == 8 and d.get("1") == 3:
        return "QUARK"                    # the 4 major : 8 minor private hexad
    return "other"


def partitions(n=15, k=3):
    """Every partition of n pairs into disjoint k-subsets. 1,401,400 for (15,3)."""
    out = []

    def go(rem, acc):
        if not rem:
            out.append(tuple(acc))
            return
        a = rem[0]
        for combo in itertools.combinations(rem[1:], k - 1):
            go([x for x in rem[1:] if x not in combo], acc + [(a,) + combo])
    go(list(range(n)), [])
    return out


def half_counts(P, pt):
    """(within, quark-dark, quark-shared, dark-shared, quark-quark) counts of +-1/2."""
    QK, D, S = [], None, None
    for t in pt:
        k = hexad_kind(P, t)
        H = [x for i in t for x in P[i]]
        if k == "QUARK":
            QK.append(H)
        elif k == "DARK":
            D = H
        elif k == "SHARED":
            S = H

    def h(pairs):
        return Counter(overlap_label(a, b) for a, b in pairs).get("1/2", 0)
    within = sum(h(itertools.combinations(H, 2)) for H in QK + [D, S])
    qd = h((a, b) for H in QK for a in H for b in D)
    qs = h((a, b) for H in QK for a in H for b in S)
    ds = h((a, b) for a in D for b in S)
    qq = h((a, b) for i in range(3) for j in range(i + 1, 3)
           for a in QK[i] for b in QK[j])
    return within, qd, qs, ds, qq


def main():
    R = Registry("PF_SEAM")
    NS = carrier()
    P = belt_pairs(NS)
    R.check("the belt is 30 seats in 15 antipodal pairs, so it partitions into FIVE hexads "
            "of three -- which is what the corpus's 'dark 6 / private 18 / shared 6' = 30 "
            "actually asserts", len(P) == 15 and 15 % 3 == 0,
            fault=(len(P) == 0), fault_must_be=False,
            detail="6 + 18 + 6 = 30 = the whole belt; 18 = three private hexads of six")

    parts = partitions()
    good = [pt for pt in parts
            if tuple(sorted(hexad_kind(P, t) for t in pt))
            == ("DARK", "QUARK", "QUARK", "QUARK", "SHARED")]
    R.note("partitions of the 15 pairs into 5 hexads", len(parts))
    R.check("⚑⚑ THE CORPUS'S BELT DECOMPOSITION IS REAL AND RARE: exactly %d of %d "
            "partitions give 1 DARK + 3 QUARK(4:8) + 1 SHARED -- 1 in %d"
            % (len(good), len(parts), len(parts) // max(len(good), 1)),
            len(good) == 40,
            fault=(len(good) == len(parts)), fault_must_be=False,
            detail="A description this rare is a STRUCTURE, not loose wording. Identified by "
                   "the corpus's OWN fingerprints, not my labels. (Control: if every "
                   "partition matched, the fingerprints would carry no information.)")

    counts = Counter(half_counts(P, pt) for pt in good)
    for k, v in counts.most_common():
        R.note("   x%-3d (within, quark-dark, quark-shared, DARK-SHARED, QUARK-QUARK)"
               % v, k)

    R.check("⚑⚑⚑ THE THIRD CURRENCY IS EXACTLY ZERO WITHIN EVERY HEXAD -- 0 of 75 internal "
            "pairs, in ALL %d partitions" % len(good),
            len(good) == 40 and len(counts) > 0 and all(k[0] == 0 for k in counts),
            fault=any(k[0] != 0 for k in counts), fault_must_be=False,
            detail="5 hexads x 15 internal pairs = 75. None of the three corpus censuses "
                   "contains a 1/2 entry, and the measurement agrees exactly. ⇒ +-1/2 is "
                   "what you pay to LEAVE a hexad.")

    ds_hit = sum(v for k, v in counts.items() if k[3] > 0)
    qq_hit = sum(v for k, v in counts.items() if k[4] > 0)
    R.check("⛔⛔⛔ REFUTED: the corpus's '+-1/2 ... APPEARING ONLY AT THE QUARK-SNARE SEAM' "
            "IS FALSE AS WRITTEN -- DARK-SHARED (snare-snare) carries it in %d of %d "
            "partitions and QUARK-QUARK (private-private) in %d of %d, and QUARK-QUARK "
            "carries MORE of it than either seam" % (ds_hit, len(good), qq_hit, len(good)),
            ds_hit == len(good) and qq_hit == len(good)
            and all(k[4] >= max(k[1], k[2]) for k in counts),
            fault=(ds_hit == 0 and qq_hit == 0), fault_must_be=False,
            detail="⇒ WHAT SURVIVES IS SIMPLER AND STRONGER: +-1/2 IS THE CROSS-HEXAD "
                   "CURRENCY -- exactly zero inside, nonzero across every pair. ⚠ THE FORK "
                   "I CANNOT CLOSE: my hexads are identified by CENSUS, not by the corpus's "
                   "POLAR RINGS (10/10/10), which is not built here or in pf/hexad.py. If "
                   "the corpus's hexads are among these 40, the 'only' is refuted; if they "
                   "are NOT, then its stated fingerprints do not match its own hexads -- a "
                   "different defect, not a rescue. NOT CLOSED, NOT CLAIMED. (Control: "
                   "finding +-1/2 at NEITHER non-seam coupling would have confirmed the "
                   "corpus instead.)")

    R.check("⚠ AND THERE ARE TWO SUB-FAMILIES, which the corpus does not mention: %s"
            % sorted(counts.values(), reverse=True),
            len(counts) == 2 and sorted(counts.values(), reverse=True) == [30, 10],
            fault=(len(counts) == 1), fault_must_be=False,
            detail="30 read (32,32,16,40) and 10 read (24,24,24,48) -- the second fully "
                   "symmetric across both snares. EXACT COUNTS, not a spread.")

    R.note("⛔ NO MAGNETISM IS MEASURED",
           "the corpus calls this 'the EM hunt'; a hunt is an OPEN ITEM. Nothing here is a "
           "magnetic claim.")
    R.note("⛔ NO ELECTRIC CHARGE IS COMPUTED",
           "F14's Q = T3 + Y is mass-founded and ENGINE RULE 2 closes that route. Currency "
           "is what the framework carries. See pf/currency.py.")
    R.note("⛔ NO RTL, NO DATAPATH, NO SILICON", "exact Z[phi] overlaps, integer counting")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
