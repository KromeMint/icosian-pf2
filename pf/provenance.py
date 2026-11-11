"""provenance.py -- a PREDICTION may not contain a MEASURED TARGET in its input path.

⛔ WHY: sin^2 theta_W = 1/phi^3 agrees to two digits and is 121.20 sigma out. F17's own
   derivation row says it was obtained by "INVERSION-THEN-MATCH (not derivation)" -- the
   measurement SELECTED the exponent 3. Its agreement carries no information, and I had to
   audit that BY HAND. This makes it mechanical.

⚑ CO's correction, 110754Z: "koide is derived in our corpus, not provided or injected."
  F9 derives Q = sum a_k^2/(sum a_k)^2 = 1/3 + A^2/6 from sum cos = 0 and sum cos^2 = 3/2
  over C3 -- THEOREM (R24), delta-independent and m-free. Koide's 1981 empirical ratio is a
  SECOND, INDEPENDENT ARRIVAL at the same number. ⇒ So the row is NOT "Koide's value, which
  we matched". It is "the framework derives 2/3; lepton masses independently give
  0.666660511". The name is not the source, and labelling it as the source was my error.
"""

__all__ = ["NATIVE", "CALIB", "TARGET", "Tagged", "predict", "ProvenanceError"]

NATIVE = "NATIVE"            # from the carrier: phi, arccos(1/3), counts, small integers
CALIB = "CALIBRATION"        # GM, J2, RE -- F17's consistency layer, the ARCHITECTURE
TARGET = "MEASURED-TARGET"   # a published measurement. NEVER legal in a prediction path.


class ProvenanceError(Exception):
    pass


class Tagged:
    """A number that carries where it came from. Arithmetic propagates the worst tag."""
    __slots__ = ("v", "tag", "why")
    _ORDER = {NATIVE: 0, CALIB: 1, TARGET: 2}

    def __init__(self, v, tag, why=""):
        self.v, self.tag, self.why = v, tag, why

    def _c(s, o):
        return o if isinstance(o, Tagged) else Tagged(o, NATIVE, "literal")

    def _mix(s, o, v):
        o = s._c(o)
        tag = s.tag if Tagged._ORDER[s.tag] >= Tagged._ORDER[o.tag] else o.tag
        why = s.why if tag == s.tag else o.why
        return Tagged(v, tag, why)

    def __add__(s, o): return s._mix(o, s.v + s._c(o).v)
    def __radd__(s, o): return s._mix(o, s._c(o).v + s.v)
    def __sub__(s, o): return s._mix(o, s.v - s._c(o).v)
    def __rsub__(s, o): return s._mix(o, s._c(o).v - s.v)
    def __mul__(s, o): return s._mix(o, s.v * s._c(o).v)
    def __rmul__(s, o): return s._mix(o, s._c(o).v * s.v)
    def __truediv__(s, o): return s._mix(o, s.v / s._c(o).v)
    def __rtruediv__(s, o): return s._mix(o, s._c(o).v / s.v)
    def __pow__(s, k): return Tagged(s.v ** k, s.tag, s.why)
    def __neg__(s): return Tagged(-s.v, s.tag, s.why)
    def __repr__(s): return "Tagged(%r,%s)" % (s.v, s.tag)


def predict(name, t):
    """Assert that `t` is a PREDICTION: no MEASURED-TARGET anywhere in its path."""
    if not isinstance(t, Tagged):
        raise ProvenanceError("%s: untagged value cannot be audited" % name)
    if t.tag == TARGET:
        raise ProvenanceError(
            "%s is NOT A PREDICTION: a MEASURED TARGET is in its input path (%s). "
            "Its agreement is circular." % (name, t.why))
    return t.v
