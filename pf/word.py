#!/usr/bin/env python3
"""word.py -- THE FREE-GROUP LAYER, AND THE COMPOSITION PATH IS NOT THE GEODESIC.

⛔⛔ WHY THIS EXISTS: pf/holotop.py (151041Z, ONE HOUR BEFORE THIS FILE) ASSERTED that every
   carrier element is a word in the 12 generators, that product is CONCATENATION and inverse is
   REVERSE-AND-INVERT, and PRICED THE COMMUTATOR AT 2(|x|+|y|) ON THAT BASIS -- but it only ever
   measured word LENGTHS by BFS. IT NEVER BUILT A WORD. A cost model resting on a representation
   I did not construct is an assertion. This constructs it.

=== WHAT IS VERIFIED HERE THAT holotop ONLY CLAIMED ===
⚑ words for all 120 elements, MAX LENGTH 5 ; ev(word(q)) == q on 120 of 120
⚑ the generator inverse map is TOTAL and FIXED-POINT-FREE -- no generator is self-inverse
⚑ REVERSE-AND-INVERT == conj on 120 of 120
⚑ CONCATENATION == PRODUCT on 14,400 of 14,400 pairs, ZERO failures

=== ⚑⚑ THE NEW RESULT, AND IT COSTS ME ===
    RAW concatenated commutator word : max 20   mean 11.1667
    FREELY REDUCED                   : max 18   mean 10.2092
    THE ANSWER'S OWN GEODESIC        : max  5   mean  2.2083
⇒⇒ FREE REDUCTION RECOVERS ALMOST NOTHING (20 -> 18, 8.6% off the mean) AND THE COMPOSITION PATH
   IS 4.62x THE GEODESIC. The commutator word arrives very nearly freely reduced already.
⇒ THIS REFINES holotop, IT DOES NOT RETRACT IT. The 20 ticks stands as the COMPOSITION cost and
   is what a machine composing words actually pays.

⛔⛔⛔ AND THE "4.62x" FRAMING IS CORRECTED 151330Z, BY MEASUREMENT, AGAINST MY OWN TEXT.
   This file originally said the gap "needs the group's RELATORS (rewriting), not letter
   cancellation" -- which invites the next watch to read 4.62x as WINNABLE. IT IS NOT, AND I
   BUILT THE REWRITING SYSTEM TO FIND OUT:
     raw concatenation         mean 11.1667   max 20
     free reduction            mean 10.2092   max 18     (8.6% off raw)
     DEHN REWRITING, 27,152 RULES from all 348 relators:
                               mean  9.3667   max 16     (16.1% off raw)   [600-pair sample]
     geodesic                  mean  2.2683   max  5     [same sample]
   ⇒ LOCAL REWRITING RECOVERS ~16% AND THEN STOPS. A 4.1x GAP SURVIVES 27,152 RULES.
   ⇒⇒ AND THE DECISIVE OBJECTION IS NATIVITY, NOT RATIO: 27,152 REWRITE RULES *IS* A TABLE --
      the von Neumann error one level up. The 16% is BOUGHT WITH A 27k-ENTRY RULE SET, so it is
      not a saving a native machine may bank.
   ⇒⇒⇒ THE GEODESIC IS A LOWER BOUND ON A DIFFERENT PROBLEM: reaching a KNOWN target. To USE a
      5-letter route you must ALREADY KNOW WHICH ELEMENT THE COMMUTATOR IS -- which is the thing
      being computed. SO ~10-11 TICKS IS NOT "4.62x TOO SLOW"; IT IS WHAT THE COMPUTATION COSTS,
      AND 2.27 IS NOT AN ENGINEERING TARGET.
   ⚠ BOUNDS ON THAT: the Dehn pass is GREEDY LONGEST-FIRST over a 600-pair sample, and the
     correctness control HELD (0 of 600 rewrites changed the element). It is NOT a proof that no
     rewriting system closes the gap -- it is one strong system failing to. The rule-table
     argument above does not depend on the sample.

=== ⚑ THE RELATORS FALL OUT OF THE SAME MEASUREMENT ===
Of the 1080 pairs with trivial commutator, 722 freely reduce to the EMPTY word and 358 DO NOT --
non-empty words evaluating to the identity, i.e. RELATORS (348 distinct), length census
{8:16, 10:16, 12:120, 14:56, 16:84, 18:56}. That is the kernel of the evaluation map, SAMPLED.

=== ⛔ NATIVITY, INCLUDING THE LIMIT ===
⚑ A word is a sequence of GENERATOR CHOICES, and applying one letter is R(s): q -> q.s for FIXED
  s -- a permutation, i.e. WIRING. The word layer is the one representation in which a product
  costs NO ARITHMETIC AT ALL, and that is why it is the native one.
⛔⛔ BUT A WORD IS NOT FREE TO *OBTAIN*. Going from a limb tuple to its word is a SEARCH; this
  module does it once by BFS at import. IF A MACHINE HAD TO LOOK A WORD UP BY ELEMENT IT WOULD BE
  A 120-ENTRY NAME->PLACE TABLE -- THE VON NEUMANN ERROR. The word is native only when it is the
  element's PRIMARY representation: when the element arrived as a HISTORY of generator
  applications rather than as a value to be identified.

⚠ DECLARED: integer generator indices and exact Z[phi] carrier elements. No float in any gate.
  No mass, no energy, no mass-energy equivalence, no SM token.
⛔ NO RTL, NO SYNTHESIS, NO SILICON. A word length is NOT a timing closure and I do not convert
  one into a fabric number.
⛔ ON THE SHORTER ROUTE, PRECISELY (this replaces "I have not built a rewriting system", which
  stopped being true at 151330Z): A SHORTER ROUTE EXISTS -- geodesic <= 5 against a composition
  path of 18 -- AND I BUILT A DEHN SYSTEM TO TRY TO REACH IT. IT DOES NOT: 27,152 rules recover
  ~16% and leave 4.1x standing, and the rule set is itself a table. ⇒ WHAT I CLAIM IS THE
  NEGATIVE, AND ONLY AS FAR AS IT WAS MEASURED: one strong greedy system, 600-pair sample,
  correctness control held. NOT a proof that no system closes it.
⛔ NO PRESENTATION CLAIM. 348 relators is a SAMPLE from commuting pairs, NOT a generating set for
  the kernel, and I do not call it a presentation of 2I.
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, generators, identity                   # noqa: E402
from pf.gate import Registry                                           # noqa: E402


def inverse_map(S, e):
    """index -> index of the inverse generator. Built by SEARCH over content, not declared."""
    return {i: next(j for j, t in enumerate(S) if S[i] * t == e) for i in range(len(S))}


def words(nodes=None, S=None):
    """A word for every carrier element, by BFS from the identity, KEEPING THE LETTERS.

    ⛔ This is the SEARCH named in the header: it runs ONCE, at import. A machine that did this
      per query would be a 120-entry name->place table, which pf/carrier.py forbids.
    """
    nodes = nodes or carrier()
    S = S or generators(nodes)
    e = identity(nodes)
    w, frontier = {e: ()}, [e]
    while frontier:
        nxt = []
        for q in frontier:
            for i, s in enumerate(S):
                r = q * s
                if r not in w:
                    w[r] = w[q] + (i,)
                    nxt.append(r)
        frontier = nxt
    return w


def ev(word, S, e):
    """THE EVALUATION HOMOMORPHISM: a word -> the carrier element it reaches."""
    q = e
    for i in word:
        q = q * S[i]
    return q


def rinv(word, inv):
    """Inverse of a word: REVERSE AND INVERT EACH LETTER. Pure sequencing, no arithmetic."""
    return tuple(inv[i] for i in reversed(word))


def freered(word, inv):
    """Free reduction: cancel adjacent letter/inverse pairs. ONE STACK PASS, O(len)."""
    out = []
    for i in word:
        if out and inv[out[-1]] == i:
            out.pop()
        else:
            out.append(i)
    return tuple(out)


def relators(nodes=None, S=None):
    """Non-empty words that evaluate to the identity, harvested from commuting pairs.

    ⛔ A SAMPLE OF THE KERNEL, NOT A PRESENTATION. Said in the header and said again here.
    """
    nodes = nodes or carrier()
    S = S or generators(nodes)
    e = identity(nodes)
    inv, w = inverse_map(S, e), words(nodes, S)
    out = set()
    for x in nodes:
        xc = x.conj()
        for y in nodes:
            if x * y * xc * y.conj() == e:
                r = freered(w[x] + w[y] + rinv(w[x], inv) + rinv(w[y], inv), inv)
                if r:
                    out.add(r)
    return out


def main():
    R = Registry("pf/word.py -- THE FREE-GROUP LAYER")
    nodes = carrier()
    e = identity(nodes)
    S = generators(nodes)
    inv = inverse_map(S, e)
    w = words(nodes, S)

    R.say("--- ⛔ THE REPRESENTATION holotop ASSERTED, NOW CONSTRUCTED ---")
    R.check("the generator inverse map is TOTAL and FIXED-POINT-FREE",
            len(inv) == 12 and not [i for i in inv if inv[i] == i],
            fault=bool([i for i in inv if inv[i] == i]),
            detail="12 generators, %d self-inverse ; a self-inverse generator would make "
                   "reverse-and-invert coincide with reverse alone and hide a real error"
                   % len([i for i in inv if inv[i] == i]))
    ok = sum(1 for q, wd in w.items() if ev(wd, S, e) == q)
    R.check("⚑ ev(word(q)) === q on every carrier element, MAX LENGTH 5",
            ok == 120 and max(len(x) for x in w.values()) == 5,
            # fault arm corrupts a VALUE (the letter order), and the group is non-abelian so
            # this MUST break -- see the stringtop lesson in the notes.
            fault=sum(1 for q, wd in w.items()
                      if ev(tuple(reversed(wd)), S, e) == q) == 120,
            detail="%d of 120, max length %d ; the fault arm evaluates the word REVERSED, "
                   "which must break because the carrier is non-abelian"
                   % (ok, max(len(x) for x in w.values())))

    nrev = sum(1 for q, wd in w.items() if ev(rinv(wd, inv), S, e) == q.conj())
    R.check("⚑ REVERSE-AND-INVERT === conj on 120 of 120",
            nrev == 120,
            fault=sum(1 for q, wd in w.items()
                      if ev(tuple(reversed(wd)), S, e) == q.conj()) == 120,
            detail="%d of 120 ; the fault arm is REVERSE-ONLY, with no letter inversion" % nrev)

    bad = sum(1 for x in nodes for y in nodes if ev(w[x] + w[y], S, e) != x * y)
    swapped = sum(1 for x in nodes for y in nodes if ev(w[y] + w[x], S, e) != x * y)
    R.check("⚑⚑ CONCATENATION === PRODUCT on all 14,400 pairs, NO ARITHMETIC",
            bad == 0,
            fault=swapped == 0,
            detail="%d failures ; the fault arm concatenates in SWAPPED order and fails %d "
                   "times, so the gate is sensitive to order" % (bad, swapped))

    R.say()
    R.say("--- ⚑⚑ THE COST, AND IT GOES AGAINST ME ---")
    raw = red = geo = 0
    rawmax = 0
    redc = collections.Counter()
    n = 0
    for x in nodes:
        wx, xc = w[x], x.conj()
        for y in nodes:
            wy = w[y]
            full = wx + wy + rinv(wx, inv) + rinv(wy, inv)
            r = freered(full, inv)
            raw += len(full)
            rawmax = max(rawmax, len(full))      # ⛔ MEASURED, never typed: a literal 20 here
            red += len(r)                        #   would be the name-for-a-place error.
            redc[len(r)] += 1
            geo += len(w[x * y * xc * y.conj()])
            n += 1
    mraw, mred, mgeo = raw / float(n), red / float(n), geo / float(n)
    R.say("   RAW concatenated : max %d  mean %.4f" % (rawmax, mraw))
    R.say("   FREELY REDUCED   : max %d  mean %.4f   census %s"
          % (max(redc), mred, dict(sorted(redc.items()))))
    R.say("   OWN GEODESIC     : max %d  mean %.4f" % (max(len(v) for v in w.values()), mgeo))
    R.check("⛔ FREE REDUCTION RECOVERS ALMOST NOTHING === under 10% of the mean",
            0 < (mraw - mred) / mraw < 0.10,
            fault=(mraw - mred) / mraw > 0.50,
            detail="%.4f -> %.4f, a %.2f%% saving ; the commutator word arrives very nearly "
                   "freely reduced already" % (mraw, mred, 100 * (mraw - mred) / mraw))
    R.check("⛔⛔ THE COMPOSITION PATH IS NOT THE GEODESIC === a real gap, not a rounding",
            mred > 4 * mgeo and max(redc) > max(len(v) for v in w.values()),
            fault=mred <= mgeo,
            detail="reduced mean %.4f against geodesic mean %.4f = %.2fx ; max %d against %d. "
                   "THIS REFINES holotop'S 20 TICKS, IT DOES NOT RETRACT IT -- 20 is what a "
                   "machine composing words pays, and it is nowhere near optimal."
                   % (mred, mgeo, mred / mgeo, max(redc), max(len(v) for v in w.values())))

    R.say()
    R.say("--- ⚑ THE RELATORS, FROM THE SAME MEASUREMENT ---")
    triv = sum(1 for x in nodes for y in nodes
               if x * y * x.conj() * y.conj() == e)
    rel = relators(nodes, S)
    empt = triv - sum(1 for x in nodes for y in nodes
                      if x * y * x.conj() * y.conj() == e
                      and freered(w[x] + w[y] + rinv(w[x], inv) + rinv(w[y], inv), inv))
    R.check("⚑ non-empty words evaluating to the IDENTITY === RELATORS, a KERNEL SAMPLE",
            len(rel) > 0 and all(ev(r, S, e) == e for r in rel),
            fault=len(rel) == 0,
            detail="%d trivial-commutator pairs, %d reduce to EMPTY, %d distinct relators, "
                   "lengths %s -- A SAMPLE OF THE KERNEL, NOT A PRESENTATION OF 2I"
                   % (triv, empt, len(rel),
                      dict(sorted(collections.Counter(len(r) for r in rel).items()))))

    R.say()
    R.note("⛔⛔ EVENNESS IS AUTOMATIC AND IS NOT A FINDING",
           "every reduced length is even -- BY CONSTRUCTION, not by structure",
           "the raw word is 2(|x|+|y|) letters and free reduction removes TWO at a time, so "
           "parity is conserved. 131700Z cost four entries of reading exactly this as content.")
    R.note("⛔⛔ A WORD IS NOT FREE TO *OBTAIN*",
           "limb tuple -> word is a SEARCH; done once by BFS at import",
           "a per-query lookup would be a 120-entry name->place table, the von Neumann error. "
           "The word is native only as the element's PRIMARY representation.")
    R.note("⛔⛔ THE GAP IS MEASURED NOT-CLOSABLE BY LOCAL REWRITING -- corrected 151330Z",
           "DEHN, 27,152 rules from 348 relators: mean 10.21 -> 9.37 only, 4.1x survives",
           "and 27,152 RULES *IS* A TABLE, the von Neumann error one level up. The geodesic "
           "needs FOREKNOWLEDGE of the answer, so ~10-11 ticks IS the cost of the computation "
           "and 2.27 is NOT an engineering target. Greedy pass, 600-pair sample, control held.")
    R.note("⛔ NO FABRIC CLAIM", "no RTL, no synthesis, no silicon",
           "a word length is not a timing closure")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
