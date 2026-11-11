"""gate.py -- NO PASS WITHOUT A FIRED FAULT.

⛔⛔⛔ THE SIX ERRORS THIS EXISTS TO CATCH, ALL FROM ONE WATCH (110724Z):
  1. FOUR gates printed a real FAILED line and exited rc=0 -- invisible to any harness
     that greps rc (M145).
  2. My inventory read the verdict TOKEN and called it rc -> 13 false accusations, which
     is defect 1 committed inside the instrument built to find it.
  3. A planted swap of two tick images DID NOT FIRE: the corrupted permutation still had
     order 30. Order-30 closure leaks at 1% (4/400) (M148).
  4. My n_s fault was on the wrong constant: n_s is insensitive to phi, it discriminates
     on the COUNT 119 (M159).
  5. My Born-multiset control did not discriminate: a second-shell pair gives the SAME
     multiset; the gate passed on the transport ORDER instead (M154).
  6. `ck(label, True)` -- a hardcoded conclusion printed past its own failing gate. Three
     separate instances.

⇒ RULE: a check may only be RECORDED as PASS if its paired FAULT was RUN and FAILED.
  A check with no fault is UNCONTROLLED and reports as such -- never as PASS.
"""
import sys

__all__ = ["Registry"]


class Registry:
    def __init__(self, title):
        self.title = title
        self.rows = []          # (label, state, detail)
        self.lines = []

    def say(self, s=""):
        self.lines.append(s)

    # ---- the only way to record a pass
    def check(self, label, ok, fault=None, fault_must_be=False, detail=""):
        """ok: the measurement. fault: the SAME predicate re-evaluated on a deliberately
        corrupted input. The fault MUST evaluate to fault_must_be (default False) or the
        check is UNCONTROLLED regardless of `ok`."""
        if fault is None:
            state = "UNCONTROLLED"
        elif bool(fault) != bool(fault_must_be):
            state = "FAULT-DID-NOT-FIRE"
        elif not ok:
            state = "FAIL"
        else:
            state = "PASS"
        self.rows.append((label, state, detail))
        self.lines.append("  [%-18s] %-46s %s" % (state, label, detail))
        return state == "PASS"

    def note(self, label, value, detail=""):
        """A reported number with NO claim attached. Cannot pass or fail."""
        self.rows.append((label, "NOTE", detail))
        self.lines.append("  %-20s %-46s %s" % ("(note)", "%s = %s" % (label, value),
                                                detail))

    def report(self):
        bad = [r for r in self.rows if r[1] in ("FAIL", "FAULT-DID-NOT-FIRE")]
        unc = [r for r in self.rows if r[1] == "UNCONTROLLED"]
        pas = [r for r in self.rows if r[1] == "PASS"]
        self.lines.append("")
        self.lines.append("  PASS %d · FAIL %d · FAULT-DID-NOT-FIRE %d · UNCONTROLLED %d"
                          % (len(pas),
                             len([r for r in self.rows if r[1] == "FAIL"]),
                             len([r for r in self.rows if r[1] == "FAULT-DID-NOT-FIRE"]),
                             len(unc)))
        for lab, st, d in bad:
            self.lines.append("  ⛔ %s: %s" % (st, lab))
        for lab, st, d in unc:
            self.lines.append("  ⚠ UNCONTROLLED (no fault supplied): %s" % lab)
        # ⛔ an UNCONTROLLED check is not a failure, but it is not evidence either, and the
        #   token says so rather than letting it pass silently into a green count.
        tok = "VERIFIED" if (not bad and not unc) else \
              ("UNCONTROLLED" if not bad else "FAIL")
        self.lines.append("%s_%s" % (self.title, tok))
        print("\n".join(self.lines))
        return 0 if not bad else 1
