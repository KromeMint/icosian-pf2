#!/usr/bin/env python3
"""holotop.py -- THE TOP AS A POSITION. FREE IN SPACE, COSTS TIME.

⛔⛔⛔ CO 150953Z: "stop building linear math, hailo build native, build holonomic compute,
   no von neumann or harvard allowed." I had built J = A^2+B^2+C^2-ABC as a POLYNOMIAL TO
   EVALUATE -- 20 integer multiplies, 1251 CARRY8 at LW=16, carry chains growing with width.
   THAT IS AN ALU AND THE CARRY CHAIN WAS THE FINDING. This module is the answer.

=== THE OBJECT ===
`conj` IS the inverse on the carrier, so [x,y] = x.y.x_bar.y_bar is a GROUP ELEMENT, and the
Fricke identity gives J = 2 + tr([x,y]). And tr(q) = 2.Re(q) IS the w-limb pair, already
riding with the node.
⚠⚠ THAT PREMISE IS PRIOR WORK AND IT IS PRIOR WORK IN THE MODULE I CONDEMNED: rtl/ztop.sv:8
   already says "tr(q) = 2.Re(q) IS THE LIMB PAIR ITSELF: no division, no readout shift."
   ⇒ I HAD THE KEY INSIGHT ON LINE 8 OF THE FILE AND BUILT THE POLYNOMIAL ANYWAY. The turnover
   confessed this generally ("I cited all of it in the assessment and then built an adder tree");
   this is the specific line. WHAT IS NEW HERE IS NOT THE TRACE IDENTITY -- IT IS THAT THE
   *COMMUTATOR'S* LIMB PAIR GIVES J DIRECTLY, WHICH IS WHAT MAKES THE POLYNOMIAL REDUNDANT.
   (Found 151430Z by applying my own new standing order -- search the words of every PREMISE,
   not just the headline. I had searched `commutator` and `w-limb` but never `tr(q)`.)
Therefore
    J = (w_a + 2, w_b)  of the commutator      -- ZERO multiplies, ONE constant offset
⚑⚑ POSITION route vs POLYNOMIAL route: 14,400 of 14,400 carrier pairs BIT-IDENTICAL.
   THE POLYNOMIAL IS PROVABLY REDUNDANT. That is the whole point of the module.

⛔⛔⛔ ATTRIBUTION CORRECTED 151200Z -- FOUR OF THE NINE GATES BELOW WERE ALREADY IN THE STACK
   AND I SHIPPED THEM AS MINE. The claims index found them one watch later, which is exactly the
   110724Z failure ("I READ THE LADDER'S SUMMARY INSTEAD OF THE REPO") repeated:
     · DIAMETER 5 + the census {0:1,1:12,2:32,3:42,4:32,5:1}  -> pf/scale_bridge.py:104
     · THE UNIQUE FAR ELEMENT IS THE ANTIPODE  -> pf/scale_bridge.py:104, pf/shadow.py:149
       (and shadow states it STRONGER: eccentricity is 5 for ALL 30 belt seats, antipode unique)
     · EXACTLY 9 CONJUGACY CLASSES -> pf/selftest.py:142
     · S IS CONJUGATION-CLOSED -> pf/selftest.py, pf/field.py:23, AND IN A STRONGER FORM:
       S IS A SINGLE CONJUGACY CLASS, which implies closure. I proved the weaker fact.
   THE GATES ARE KEPT because re-gating a premise in the context that uses it is legitimate --
   BUT THEY ARE PRIOR WORK AND ARE NOW LABELLED AS SUCH. What is genuinely new here is TWO
   things and only two: J AS A POSITION (zero multiplies, 14,400/14,400) and J DETERMINES THE
   DISTANCE.
⛔⛔ AND THE ATTRIBUTION I MISSED MATTERS MORE THAN THE DUPLICATION: the stack already names what
   diameter 5 IS -- "diameter 5 = CAUSAL DEPTH OF THE TEMPORAL FIELD" (host/tg_relaxation_
   twobody.py:14) and the corpus's own R7, quoted at rtl/gen_zprop9.py:13: "GRAPH DIAMETER 5
   (THE CAUSAL DEPTH, R7)". ⇒⇒ SO THE RESULT IS NOT "J DETERMINES A GRAPH DISTANCE". IT IS:
   ⚑⚑⚑ J DETERMINES A CAUSAL DEPTH -- the Fricke invariant of a commutator fixes how many
   propagative ticks separate that commutator from the identity. THAT IS A PHYSICAL STATEMENT
   AND I MISSED IT BY NOT READING MY OWN STACK. R7 and the causal-depth reading are the corpus's,
   NOT MINE; what is mine is that J FIXES IT.

=== ⚑⚑ AND J IS A GRAPH DISTANCE -- DERIVED, NOT OBSERVED ===
Cayley graph of 2I on S = the 12 neighbours of the identity: DIAMETER 5, word-length census
{0:1, 1:12, 2:32, 3:42, 4:32, 5:1}, and THE UNIQUE ELEMENT AT DISTANCE 5 IS -e, THE ANTIPODE.
⚠ BOTH OF THOSE ARE PRIOR WORK -- pf/scale_bridge.py:104. Re-measured here, not discovered here.
Every one of the nine J values sits at EXACTLY ONE distance:
    (4,0)->0   (2,1)->1   (1,1),(3,0)->2   (2,0),(3,-1)->3   (1,0),(2,-1)->4   (0,0)->5
J is strictly FINER than distance: nine classes against six.
⇒ MECHANISM, MEASURED END TO END RATHER THAN ADMIRED: 2I has EXACTLY NINE CONJUGACY CLASSES
  (sizes [1,1,12,12,12,12,20,20,30]); the W-LIMB IS A COMPLETE CLASS INVARIANT (9 <-> 9,
  bijective); S IS CONJUGATION-CLOSED, so the Cayley metric is conjugation-invariant and
  distance is a CLASS FUNCTION. J labels the class; the class fixes the distance.
⛔ 131700Z cost four entries of explaining a structure by looking at it. The two premises are
  therefore GATED SEPARATELY below -- if either fails, the derivation is void.
⛔⛔ DO NOT READ THIS AGAINST pf/evolve.py:118, WHICH GATES "THE TICK DOES **NOT** PRESERVE CLASS
  FUNCTIONS". THEY ARE NOT IN CONFLICT AND THEY ARE NOT THE SAME KIND OF STATEMENT:
    · HERE: the CAYLEY DISTANCE FROM e is a class FUNCTION -- one specific function on the group,
      constant on conjugacy classes. It is defined from S, and S is conjugation-closed.
    · THERE: the TICK C(q) = g5.q.g6 is an OPERATOR that does not MAP class functions to class
      functions (and that gate has its own control -- the input read 0 violations).
  A property of one function is not a property of an operator's action on all of them. I checked
  this rather than assuming it, because the words collide and a later reader will hit them.
  ⚑ AND NOTE WHICH OPERATOR THIS MODULE LEANS ON: S / the Cayley graph, NEVER C.

=== ⛔ THE HONEST COST MODEL, INCLUDING THE PART THAT DOES NOT FAVOUR ME ===
A group product with BOTH operands at runtime IS NOT A FIXED RELABEL. R(s): q -> q.s for FIXED
s is a permutation = wiring = 0 LUT; (x,y) -> x.y is a binary operation, and as a lookup it is
a 14,400-ENTRY TABLE -- PRECISELY the von Neumann error the CO named ("a phase->value table is
the error that cost 92.9% of a chip"). I DO NOT CLAIM THE COMMUTATOR IS FREE WIRING.
⚑ WHAT IS TRUE, AND IT IS THE STRING-MATH FORM: every carrier element is a WORD in the 12
  generators, of length <= 5. In a word representation a product is CONCATENATION and an
  inverse is REVERSE-AND-INVERT -- both free, both pure sequencing. So the commutator costs
  2(|x|+|y|) generator applications: WORST CASE 20 TICKS, MEAN 11.1667, zero multiplies, zero
  carry chain. ⇒ THE TOP IS FREE IN SPACE AND COSTS TIME, and that is the holonomic boundary
  stated as a number instead of a slogan.

⚠ DECLARED: exact Z[phi] integers; a doubled trace IS the limb pair, so no division and no
  readout shift. No float in any gate. No mass, no energy, no mass-energy equivalence, no SM
  token. NO RTL, NO SYNTHESIS, NO SILICON.
⛔ NO FABRIC CLAIM AGAINST ztop. Its 1251 CARRY8 is a SYNTHESISED number; 20 ticks is a WORD
  LENGTH. THOSE ARE NOT THE SAME UNITS AND I AM NOT DIVIDING THEM.
⛔ ON THE PHYSICAL READING, PRECISELY: measured here is that J labels the class and the class
  fixes the distance. THAT THE DISTANCE *IS* A CAUSAL DEPTH IS THE CORPUS'S R7, NOT MY
  MEASUREMENT -- I am joining his theorem to my number, not deriving his theorem. What I do NOT
  claim is any dynamical consequence of it: nothing here says a system EVOLVES along that depth.
  (This replaces a blanket "no physical claim" that contradicted the header after 151200Z.)
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, generators, identity                   # noqa: E402
from pf.forcetop import J_of, tr                                       # noqa: E402
from pf.gate import Registry                                           # noqa: E402

OFFSET = (2, 0)           # J = 2 + tr([x,y]).  The ONLY arithmetic in the position route.


def commutator(x, y):
    """[x,y] = x.y.x_bar.y_bar -- FOUR GROUP PRODUCTS, no arithmetic on limbs.

    conj IS the inverse here (gated below), so this is a genuine group commutator and not a
    conjugate-looking expression that happens to typecheck.
    """
    return x * y * x.conj() * y.conj()


def J_position(x, y):
    """J WITHOUT EVALUATING THE POLYNOMIAL: read the commutator's w-limb, offset by 2.

    ⛔ There is no multiply in this function and that is the entire claim. The gate below
      checks it against pf/forcetop.J_of on ALL 14,400 pairs.
    """
    w = tr(commutator(x, y))
    return (w[0] + OFFSET[0], w[1] + OFFSET[1])


def word_dist(nodes=None, S=None):
    """Cayley word length of every carrier element, by BFS from the identity.

    ⛔ GENERATED, never tabulated. A hard-coded distance map would be the label->datum table
      pf/carrier.py forbids in any compute path.
    """
    nodes = nodes or carrier()
    S = S or generators(nodes)
    e = identity(nodes)
    dist, frontier = {e: 0}, [e]
    while frontier:
        nxt = []
        for q in frontier:
            for s in S:
                r = q * s
                if r not in dist:
                    dist[r] = dist[q] + 1
                    nxt.append(r)
        frontier = nxt
    return dist


def classes(nodes=None):
    """The conjugacy classes of the carrier, as frozensets of DATA."""
    nodes = nodes or carrier()
    seen, out = {}, []
    for q in nodes:
        if q in seen:
            continue
        orb = frozenset(g * q * g.conj() for g in nodes)
        for m in orb:
            seen[m] = orb
        out.append(orb)
    return out


def main():
    R = Registry("pf/holotop.py -- THE TOP AS A POSITION")
    nodes = carrier()
    e = identity(nodes)
    S = generators(nodes)

    R.say("--- ⛔ THE PREMISE: conj IS the inverse, so [x,y] is a GROUP element ---")
    ninv = sum(1 for q in nodes if q * q.conj() == e)
    R.check("conj is the INVERSE on every carrier element",
            ninv == len(nodes),
            # fault arm corrupts a VALUE (neg for conj), never a position in an argument
            # list -- see the stringtop lesson in the control list below.
            fault=sum(1 for q in nodes if q * q.neg() == e) == len(nodes),
            detail="%d of %d ; without this the 'commutator' is not a commutator and every "
                   "number below is void" % (ninv, len(nodes)))

    R.say()
    R.say("--- ⚑⚑ J AS A POSITION === J AS A POLYNOMIAL, EXHAUSTIVELY ---")
    bad = wrongoff = 0
    Jc = collections.Counter()
    for x in nodes:
        for y in nodes:
            pos = J_position(x, y)
            poly = J_of(tr(x), tr(y), tr(x * y))
            Jc[pos] += 1
            if pos != poly:
                bad += 1
            w = tr(commutator(x, y))
            if (w[0] + 1, w[1]) != poly:          # the WRONG offset, +1 instead of +2
                wrongoff += 1
    R.check("⚑⚑ ZERO-MULTIPLY J === the polynomial on all 14,400 pairs",
            bad == 0 and sum(Jc.values()) == 14400,
            fault=wrongoff == 0,
            detail="%d disagreements of %d ; the fault arm is the WRONG OFFSET (+1 for +2) "
                   "and disagrees on %d, so this gate can tell the two apart"
                   % (bad, sum(Jc.values()), wrongoff))
    R.check("⚑ J takes EXACTLY NINE values === the nine-valued dot",
            len(Jc) == 9,
            fault=len(Jc) == 1,
            detail="%s" % dict(sorted(Jc.items())))

    R.say()
    R.say("--- ⛔ THE TWO PREMISES OF THE DISTANCE RESULT, GATED SEPARATELY ---")
    Sset = set(S)
    # ⚠ PRIOR WORK, and STRONGER there: pf/selftest.py and pf/field.py:23 measured that S is
    #   a SINGLE CONJUGACY CLASS, which IMPLIES closure. I gated the weaker fact. Kept because
    #   it is the premise this module's distance result rests on.
    R.check("S is CONJUGATION-CLOSED (⚠ PRIOR: pf/selftest.py has the STRONGER 'single class')",
            all(g * s * g.conj() in Sset for s in S for g in nodes),
            fault=all(g * s * g.conj() in set(S[:6]) for s in S[:6] for g in nodes),
            detail="12 generators ; the fault arm takes HALF of S, which is not a union of "
                   "classes, and must not close")
    cl = classes(nodes)
    bytr = collections.defaultdict(set)
    for c in cl:
        bytr[tr(next(iter(c)))].add(c)
    # ⚠ PRIOR WORK: pf/selftest.py:142 already gates "EXACTLY 9 conjugacy classes, by the
    #   group op". The w-limb SEPARATING them is the part that is new here.
    R.check("the W-LIMB is a COMPLETE class invariant === 9 limbs for 9 classes "
            "(⚠ the 9 classes are PRIOR, pf/selftest.py:142; the SEPARATION is new)",
            len(cl) == 9 and len(bytr) == 9 and all(len(v) == 1 for v in bytr.values()),
            fault=len(bytr) == len(nodes),
            detail="%d classes, sizes %s ; %d distinct w-limbs. Both counts are needed: 9 "
                   "limbs over 9 classes is only an invariant if it SEPARATES them"
                   % (len(cl), sorted(len(c) for c in cl), len(bytr)))

    R.say()
    R.say("--- ⚑⚑ THE CAYLEY METRIC, AND J AS A DISTANCE ---")
    dist = word_dist(nodes, S)
    dc = dict(sorted(collections.Counter(dist.values()).items()))
    far = [q for q, d in dist.items() if d == max(dist.values())]
    # ⚠⚠ PRIOR WORK, VERBATIM: pf/scale_bridge.py:104 gates this exact census with its own
    #   firing fault arm. NOT a finding of this module. And the stack already names what it IS:
    #   "diameter 5 = CAUSAL DEPTH OF THE TEMPORAL FIELD" (host/tg_relaxation_twobody.py:14),
    #   the corpus's R7.
    R.check("DIAMETER === 5 === R7's CAUSAL DEPTH (⚠ PRIOR: pf/scale_bridge.py:104)",
            len(dist) == 120 and max(dist.values()) == 5,
            fault=max(dist.values()) == 1,
            detail="%d reached, diameter %d, census %s" % (len(dist), max(dist.values()), dc))
    # ⚠⚠ PRIOR WORK: pf/scale_bridge.py:104 and pf/shadow.py:149, the latter STRONGER
    #   (eccentricity exactly 5 for all 30 belt seats, antipode the unique seat at it).
    R.check("the UNIQUE element at maximum distance is -e, THE ANTIPODE "
            "(⚠ PRIOR: pf/scale_bridge.py:104, pf/shadow.py:149)",
            len(far) == 1 and far[0] == e.neg(),
            fault=len(far) == 1 and far[0] == e,
            detail="%d element(s) at distance 5, order %d ; the fault arm is the IDENTITY, "
                   "which is at distance 0 and must not match" % (len(far), far[0].order()))

    joint = collections.defaultdict(collections.Counter)
    for x in nodes:
        for y in nodes:
            c = commutator(x, y)
            joint[J_position(x, y)][dist[c]] += 1
    for J in sorted(joint):
        R.say("   J=%-9s -> distance %s" % (str(J), dict(sorted(joint[J].items()))))
    R.check("⚑⚑⚑ EVERY J value sits at EXACTLY ONE distance === J DETERMINES A CAUSAL DEPTH",
            all(len(v) == 1 for v in joint.values()),
            fault=len(set(next(iter(v)) for v in joint.values())) == 1,
            detail="9 J values onto %d distances ; the fault arm is the DEGENERATE case where "
                   "all nine land on ONE distance -- that would make the map a function too, "
                   "and vacuous" % len(set(next(iter(v)) for v in joint.values())))

    R.say()
    R.say("--- ⛔ THE COST, STATED AGAINST MYSELF ---")
    costs = [2 * (dist[x] + dist[y]) for x in nodes for y in nodes]
    worst, mean = max(costs), sum(costs) / float(len(costs))
    R.say("   commutator word cost 2(|x|+|y|): WORST %d ticks, MEAN %.4f" % (worst, mean))
    R.check("the worst-case J word is 20 generator applications === 2(5+5)",
            worst == 20,
            fault=worst == 0,
            detail="mean %.4f ; this is a WORD LENGTH, not a timing closure" % mean)

    R.say()
    R.note("⛔ A RUNTIME GROUP PRODUCT IS *NOT* FREE WIRING",
           "R(s) for FIXED s is a permutation; (x,y) -> x.y is a binary op",
           "as a lookup it is a 14,400-entry table -- exactly the von Neumann error the CO "
           "named. The cost here is WORD LENGTH, and it is given above rather than hidden.")
    R.note("⛔ NO FABRIC CLAIM AGAINST ztop",
           "1251 CARRY8 is SYNTHESISED; 20 ticks is a WORD LENGTH",
           "not the same units, and I am not dividing them. No RTL, no synthesis, no silicon.")
    R.note("⛔⛔ FOUR OF THESE NINE GATES ARE PRIOR WORK -- corrected 151200Z",
           "diameter, antipode, 9 classes, S-closure were ALREADY in the stack",
           "found by the claims index ONE WATCH LATE. Kept and labelled; re-gating a premise "
           "in the context that uses it is legitimate, SHIPPING IT AS NEW IS NOT. What is new "
           "here is TWO things: J as a POSITION, and J fixing the depth.")
    R.note("⚑⚑ THE DISTANCE IS R7's CAUSAL DEPTH, WHICH IS THE CORPUS'S WORD NOT MINE",
           "host/tg_relaxation_twobody.py:14, rtl/gen_zprop9.py:13 quoting R7",
           "⇒ J determines how many PROPAGATIVE TICKS separate the commutator from the "
           "identity. I missed that by not reading my own stack. R7 is his; J fixing it is mine.")
    R.note("⚑ THE FAULT ARMS CORRUPT VALUES, NEVER ARGUMENT POSITIONS",
           "pf/stringtop.py 151035Z: a rotated-triple arm COULD NOT FIRE",
           "because J is fully symmetric in A,B,C. A rotation is not a corruption.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
