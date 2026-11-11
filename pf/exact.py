"""exact.py -- EXACT ARITHMETIC IS THE DEFAULT. float requires a declared reason.

⛔ WHY: I reported 5.77e-15 as a property of C7 (it was a float residue; the truth was
   exactly 0) and 2.22e-16 as a "structural zero" (same shape). Both times the exact
   statement existed and I printed the float one.
"""
from fractions import Fraction as F

__all__ = ["Q5", "Zw", "PHI_F"]


class Q5:
    """p + q*phi over the rationals, phi^2 = phi + 1.  The CARRIER's field, Q(sqrt5)."""
    __slots__ = ("p", "q")

    def __init__(self, p=0, q=0):
        self.p = F(p)
        self.q = F(q)

    def __add__(s, o):
        o = _q5(o)
        return Q5(s.p + o.p, s.q + o.q)

    def __radd__(s, o):
        return _q5(o) + s

    def __neg__(s):
        return Q5(-s.p, -s.q)

    def __sub__(s, o):
        return s + (-_q5(o))

    def __rsub__(s, o):
        return _q5(o) + (-s)

    def __mul__(s, o):
        o = _q5(o)
        # (a+b.phi)(c+d.phi) = ac+bd + (ad+bc+bd).phi
        return Q5(s.p * o.p + s.q * o.q, s.p * o.q + s.q * o.p + s.q * o.q)

    def __rmul__(s, o):
        return s * _q5(o)

    def norm(s):
        """The Galois norm a^2+ab-b^2. Zero iff the element is zero."""
        return s.p * s.p + s.p * s.q - s.q * s.q

    def conj(s):
        """sigma: phi -> 1-phi.  sigma(a,b) = (a+b, -b)."""
        return Q5(s.p + s.q, -s.q)

    def inv(s):
        n = s.norm()
        if n == 0:
            raise ZeroDivisionError("Q5 zero has no inverse")
        c = s.conj()
        return Q5(c.p / n, c.q / n)

    def __truediv__(s, o):
        return s * _q5(o).inv()

    def __eq__(s, o):
        o = _q5(o)
        return s.p == o.p and s.q == o.q

    def __hash__(s):
        return hash((s.p, s.q))

    def is_zero(s):
        return s.p == 0 and s.q == 0

    def __repr__(s):
        return "Q5(%s,%s)" % (s.p, s.q)

    def approx(s):
        """⚠ THE ONLY float exit, and it is named so a reader sees the conversion."""
        return float(s.p) + float(s.q) * 1.6180339887498949


def _q5(x):
    return x if isinstance(x, Q5) else Q5(x, 0)


PHI_F = Q5(0, 1)


class Zw:
    """a + b*omega over the integers, omega^2 = -omega - 1.  The COLOUR field, Q(omega).
    ⛔ NOT the carrier. R18: 'The number field is Q(omega) subset Q(sqrt-3)'. The CO
      stopped me building colour on the carrier; these are DIFFERENT fields and the
      relabels differ by a SIGN: carrier (b,a+b) ADD, colour (-b,a-b) SUBTRACT."""
    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a, self.b = a, b

    def __add__(s, o):
        return Zw(s.a + o.a, s.b + o.b)

    def __sub__(s, o):
        return Zw(s.a - o.a, s.b - o.b)

    def __mul__(s, o):
        return Zw(s.a * o.a - s.b * o.b, s.a * o.b + s.b * o.a - s.b * o.b)

    def norm(s):
        return s.a * s.a - s.a * s.b + s.b * s.b

    def conj3(s):
        """sigma_3: omega -> omega^2.  (a-b, -b).  Carries COLOUR to FLAVOUR."""
        return Zw(s.a - s.b, -s.b)

    def times_omega(s):
        """ONE SUBTRACT. The colour field's relabel."""
        return Zw(-s.b, s.a - s.b)

    def __eq__(s, o):
        return s.a == o.a and s.b == o.b

    def __hash__(s):
        return hash((s.a, s.b))

    def __repr__(s):
        return "Zw(%d,%d)" % (s.a, s.b)
