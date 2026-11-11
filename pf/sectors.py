#!/usr/bin/env python3
"""sectors.py -- WHAT THE TICK CHARGES vs WHAT IT MOVES, and why conjugation can never
cross between them.

R25's sentence has two registers in it and they are NOT in the same place:
    "The conjugation action on the 12 neighbours decomposes as 1+3+3'+5; COLOUR TRIPLET =
     (3,3'), tick eigenvalues 4phi, -4/phi; TRANSPORT REGISTER = SPINOR 2 (6phi = 9.708)."
pf/colour.py verified the first half. Spinor 2 is NOT in 1+3+3'+5 at all -- so this file
asks what separates them, and the answer is the centre.

=== THE MECHANISM, AND IT IS ONE LINE ===
-1 IS CENTRAL: g.(-1).g^-1 = -1 for every one of the 120. So THE CONJUGATION ACTION
FACTORS THROUGH 2I/{+-1} = I, the icosahedral group of order 60, whose irreps are EXACTLY
the vector ones. ⇒ CONJUGATION CAN NEVER REACH A SPINOR IRREP, for any set it acts on.
⇒⇒ COLOUR IS VECTOR-SIDE BY NECESSITY, NOT BY CHOICE. And the transport register, spinor 2,
  is reachable only through the double cover. What the tick CHARGES and what it MOVES sit on
  opposite sides of the central Z/2, and no amount of conjugating crosses it.

=== WHAT IS MEASURED ===
· chi(-1) = +dim or -dim for all nine, splitting as F14 states:
      VECTOR {1,3,3',4,5}  sum 16   SPINOR {2,2',4',6}  sum 14
· AND BOTH SIDES HAVE sum dim^2 = 60. The double cover halves the regular rep, 120 = 60+60.
· THE TWO dim-4 IRREPS LIE IN DIFFERENT SECTORS -- chi(-1) = -4 (spinor, lambda = 3) and
  chi(-1) = +4 (vector, lambda = -3). Dimension alone does not tell them apart, which is
  exactly the trap M133 fell into with the dim-4 pair.
· spinor 2 carries lambda = 6phi = 9.708204, matching R25's printed 9.708.
· conjugation on the generator class reaches {1,3,3',5} -- all vector.
· CONTROL: the regular (left-multiplication) action DOES reach the spinors, and its
  multiplicities come out equal to the dimensions -- the textbook identity, which validates
  the character machinery independently of anything claimed here.

⚠ DECLARED: exact in Q(phi); floats only in printed approximations. ⛔ NO MASS, NO CHARGE:
  F14's "Q = T3 + Y is MASS-FOUNDED and NOT used" applies. The word "charges" below is about
  WHICH IRREP CARRIES A GRADING, not about electric charge. No RTL. NO SILICON.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.colour import character_table, decompose                      # noqa: E402
from pf.exact import Q5                                               # noqa: E402
from pf.field import Carrier9                                         # noqa: E402
from pf.gate import Registry                                          # noqa: E402

PHI = Q5(0, 1)
ONE = Q5(1, 0)
Z = Q5(0, 0)

F14_VECTOR = [1, 3, 3, 4, 5]
F14_SPINOR = [2, 2, 4, 6]


def sector_of(d, ch, iap):
    """VECTOR if chi(-1) = +dim, SPINOR if -dim. The central character, F14's split."""
    if (ch[iap] - Q5(d, 0)).is_zero():
        return "VECTOR"
    if (ch[iap] + Q5(d, 0)).is_zero():
        return "SPINOR"
    return None


def main():
    R = Registry("PF_SECTORS")
    C = Carrier9()
    dims, chis = character_table(C)
    ie, iap, iS = C.rep[C.e], C.rep[C.e.neg()], C.rep[C.S[0]]

    sec, lam = [], []
    for d, ch in zip(dims, chis):
        sec.append(sector_of(d, ch, iap))
        lam.append(Q5(12, 0) * (ch[iS] / Q5(d, 0)))
        R.note("dim %-2d chi(-e)=%-9s" % (d, ch[iap]),
               "%-7s lambda = %-10s %+.6f" % (sec[-1], lam[-1], lam[-1].approx()))

    R.check("the central character is +-dim on EVERY irrep (so the split is clean)",
            all(s is not None for s in sec),
            fault=any(s is None for s in sec), fault_must_be=False,
            detail="chi(-1) = +dim or -dim, never anything between")

    vec = sorted(d for d, s in zip(dims, sec) if s == "VECTOR")
    spn = sorted(d for d, s in zip(dims, sec) if s == "SPINOR")
    R.check("⚑ the split is EXACTLY F14's: vector {1,3,3',4,5} / spinor {2,2',4',6}",
            vec == F14_VECTOR and spn == F14_SPINOR,
            fault=(vec == spn), fault_must_be=False,
            detail="vector %s sum %d ; spinor %s sum %d ; total %d"
                   % (vec, sum(vec), spn, sum(spn), sum(vec) + sum(spn)))

    R.check("⚑ AND BOTH SIDES HAVE sum dim^2 = 60 -- the double cover halves the "
            "regular rep, 120 = 60 + 60",
            sum(d * d for d in vec) == 60 and sum(d * d for d in spn) == 60,
            fault=sum(d * d for d in vec) == sum(d * d for d in dims),
            fault_must_be=False,
            detail="%d + %d = 120 ; and neither side alone is the whole 120 "
                   "(the control)" % (sum(d * d for d in vec), sum(d * d for d in spn)))

    four = [(s, l) for d, s, l in zip(dims, sec, lam) if d == 4]
    R.check("⛔ THE TWO dim-4 IRREPS LIE IN DIFFERENT SECTORS -- dimension alone cannot "
            "tell them apart", {s for s, _ in four} == {"VECTOR", "SPINOR"},
            fault=len({s for s, _ in four}) == 1, fault_must_be=False,
            detail="%s ; this is exactly the dim-4 pair M133 got wrong, and the central "
                   "character is what separates them"
                   % [(s, str(l)) for s, l in four])

    sp2 = [l for d, s, l in zip(dims, sec, lam) if d == 2 and s == "SPINOR"]
    want = Q5(6, 0) * PHI
    R.check("⚑ R25's TRANSPORT REGISTER: spinor 2 carries lambda = 6.phi = 9.708204",
            any((l - want).is_zero() for l in sp2),
            fault=any((l - Q5(6, 0)).is_zero() for l in sp2), fault_must_be=False,
            detail="measured %s ; 6phi = %.6f, and it is NOT the bare 6 (the control)"
                   % ([str(l) for l in sp2], want.approx()))

    # ---- the mechanism -----------------------------------------------------
    central = all(g * C.e.neg() * g.conj() == C.e.neg() for g in C.nodes)
    R.check("-1 IS CENTRAL on all 120, so conjugation factors through 2I/{+-1} = I "
            "of order 60", central,
            fault=all(g * C.S[0] * g.conj() == C.S[0] for g in C.nodes),
            fault_must_be=False,
            detail="and a NON-central element is NOT fixed by all conjugations "
                   "(the control)")

    pi = [0] * 9
    for g in C.nodes:
        pi[C.rep[g]] = sum(1 for s in C.S if g * s * g.conj() == s)
    mult = decompose(C, pi, dims, chis)
    reach = [d for d, m in zip(dims, mult) if not m.is_zero()]
    R.check("⚑⚑ CONJUGATION REACHES ONLY VECTOR IRREPS -- colour is vector-side BY "
            "NECESSITY, not by choice",
            all(s == "VECTOR" for d, s, m in zip(dims, sec, mult)
                if not m.is_zero()),
            fault=False, fault_must_be=False,
            detail="reaches dims %s, every one vector ; the centre is in the kernel of "
                   "every conjugation, so no spinor irrep is attainable this way"
                   % sorted(reach))

    # ---- the control that validates the machinery -------------------------
    reg = [120 if c == ie else 0 for c in range(9)]
    mr = decompose(C, reg, dims, chis)
    R.check("⛔ CONTROL: the REGULAR action reaches the spinors, with multiplicity "
            "EQUAL TO THE DIMENSION -- the textbook identity",
            all((m - Q5(d, 0)).is_zero() for d, m in zip(dims, mr))
            and any(s == "SPINOR" for d, s, m in zip(dims, sec, mr)
                    if not m.is_zero()),
            fault=all(m.is_zero() for m in mr), fault_must_be=False,
            detail="multiplicities %s == dims %s ⇒ THE CHARACTER MACHINERY IS VALIDATED "
                   "INDEPENDENTLY of anything claimed above"
                   % ([str(m) for m in mr], dims))

    R.note("⇒ WHAT THE TICK CHARGES vs WHAT IT MOVES",
           "colour rides (3,3') on the VECTOR side, reachable by conjugation; transport "
           "rides spinor 2, reachable only through the double cover. The central Z/2 "
           "separates them and conjugation cannot cross it.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
