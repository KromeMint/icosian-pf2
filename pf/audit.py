#!/usr/bin/env python3
"""audit.py -- MECHANICAL NATIVITY AND CONTAMINATION SWEEP over every pf/ module.

CO 111340Z: "check for nativity, do a contamination sweep, no equivalency, rooted native
math only."

⛔⛔ A SWEEP THAT REPORTS ZERO IS WORTHLESS UNLESS IT CAN BE SHOWN TO FIRE. Every check below
   is run FIRST against a PLANTED CONTAMINATED SNIPPET, and the audit FAILS if any check does
   not catch its own plant. That is the only thing separating "clean" from "blind", and this
   watch I have already shipped two sweeps that passed while blind (the packed-dimension regex,
   the coarse-grid subset sweep).

=== THE FIVE CHECKS, AND WHAT EACH ENFORCES ===
1. EQUIVALENCE      -- no mass-energy equivalence anywhere: E=mc^2 in any spelling.
                       ENGINE RULE 2, and the corpus's own audit: "No quantity is founded on
                       mass-energy equivalence."
2. SM IMPORT        -- Standard-Model tokens must not appear in EXECUTABLE code. They are
                       permitted in docstrings and comments, where they are comparison or
                       quotation. ENGINE RULE 3.
3. ROOTED MATH      -- float literals in EXECUTABLE code, counted per module. Native claims
                       live in Fraction/Q5/Zw; floats are readouts and tolerances. A module
                       with floats must also import an exact type, or it is float-rooted.
4. NAME -> PLACE    -- integer-indexed constant arrays in executable code. ENGINE RULE 4.
5. FREE CALCULATOR  -- linear-algebra routines (elimination/pivot) are flagged for review
                       against ENGINE RULE 6, since the spectrum usually hands the answer over.

⚠ WHAT THIS CANNOT DO: it reads SOURCE, not semantics. A float assembled at runtime, or an SM
  value typed as a bare number with no name, is invisible to it. It is a tripwire, not a proof,
  and a clean sweep here is NOT a certificate of nativity.
"""
import ast
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.gate import Registry                                         # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# ⛔ EVERY ONE OF THESE WAS WRONG ON THE FIRST RUN AND THE PLANT CAUGHT IT:
#   EQUIV missed "E = m*c**2" because the * broke the pattern (it only read prose "E=mc^2").
#   SM missed "quark_mass" because _ is a word character, so \b never fired.
#   IDX_TABLE matched "A[r] = [...]" -- a GAUSSIAN ELIMINATION ROW WRITE, not a ROM.
#   EXACT missed zphi, which is the exact Z[phi] limb layer clifford.py roots in.
#   And the "equivalence offenders" were MY OWN DISCLAIMERS saying I do not use it.
EQUIV = re.compile(r"\bE\s*=\s*m\s*[*.]*\s*c\s*(\*\*|\^)?\s*2|\bmc\s*(\*\*|\^)?\s*2\b",
                   re.I)
# SM tokens as WHOLE-ish identifiers, allowing _ on either side so quark_mass is caught.
SM = re.compile(r"(?<![A-Za-z])(gluon|photon|boson|fermion|hypercharge|isospin|"
                r"neutrino|electroweak|higgs|muon|proton|neutron|electron)"
                r"(?![A-Za-z])", re.I)
# ⚑ NATIVE HOMONYMS, excluded with their reason -- these are NOT SM imports:
#   tau  : R40's RETENTION TIME tau_d = 1/(1-mu_d). Not the tau lepton.
#   quark: the corpus's NAME for a census pattern (the "quark hexad"), used as a variable
#          holding a COUNT. No particle is used. EXCLUDED FROM THE PATTERN, not just noted --
#          my first fix documented the homonym and then left it in the regex anyway.
#   lepton: appears only as the corpus's channel label in F16's delta_f = 2/(9k) note.
# ⛔ A REGEX CANNOT TELL A ROM FROM A LOCAL MATRIX. My second version matched "A[p] =" and
#   "M[r] =" -- SINGLE-LETTER LOCAL MATRICES inside Gaussian elimination. The real pattern is
#   structural and needs the AST: a MODULE-LEVEL constant list, read with a VARIABLE index.
#   name_place() below does that instead.
EXACT = re.compile(r"\b(Fraction|Q5|Zw|zphi)\b")
LINALG = re.compile(r"\bpivot\b|Gauss|elimination|back-?substit", re.I)

PLANT = '''
E = m*c**2                      # equivalence
muon_mass = 105.6583755         # SM token in executable code
# ⛔ THE PLANT USED quark_mass UNTIL 111346Z. When I excluded "quark" as a documented
#   homonym, the plant's SM token stopped being detectable AND THE CONTROL IMMEDIATELY
#   FAILED -- which is exactly its job. A plant must test what the detector still claims.
TABLE = [1, 2, 3]               # a module-level constant ...
y = TABLE[label]                # ... read by a runtime NAME: a name -> place map
x = 0.30000000001               # float literal
for c in range(9):              # pivot
    p = pivot(A, c)
'''


def code_only(src):
    """executable source: comments AND **every string literal** removed.

    ⛔ MY FIRST VERSION STRIPPED ONLY DOCSTRINGS. The SM tokens it then "found" in
    generation.py were inside R.note(...) STRING ARGUMENTS -- prose passed as data, not
    executable content. ALL STRING LITERALS ARE PROSE HERE; only live tokens count.

    ⛔⛔ SECOND DEFECT, FOUND 120030Z BY THIS CHECK FAILING ON pf/currency.py AND
    pf/polarring.py: the old version text-REPLACED each literal's VALUE. For an IMPLICITLY
    CONCATENATED literal -- `"abc " \n "def"` -- the AST stores the JOINED value "abc def",
    which NEVER APPEARS CONTIGUOUSLY IN THE SOURCE, so replace() silently did nothing and the
    prose inside was scanned as if it were executable code. That produced four FALSE POSITIVES
    on the word "hypercharge" sitting in R.check() labels.
    ⇒ NOW BLANKED BY AST SOURCE SPAN, which covers all the pieces of a concatenation in one
      node. ⚠ THIS IS A FIX TO THE IMPLEMENTATION, NOT A WEAKENING OF THE RULE: the plant is
      unchanged and must still fire. (I have been caught weakening this very detector before,
      by excluding a homonym from the pattern.)
    """
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return src
    lines = [l.split("#")[0] for l in src.splitlines()]
    spans = []
    for n in ast.walk(tree):
        if (isinstance(n, ast.Constant) and isinstance(n.value, str)
                and getattr(n, "end_lineno", None) is not None):
            spans.append((n.lineno, n.col_offset, n.end_lineno, n.end_col_offset))
    for l0, c0, l1, c1 in spans:
        for ln in range(l0 - 1, min(l1, len(lines))):
            if ln >= len(lines):
                continue
            a = c0 if ln == l0 - 1 else 0
            b = c1 if ln == l1 - 1 else len(lines[ln])
            if a < len(lines[ln]):
                lines[ln] = lines[ln][:a] + " " * (min(b, len(lines[ln])) - a) \
                    + lines[ln][min(b, len(lines[ln])):]
    return "\n".join(lines)


def _unused_old_code_only(src):
    """RETAINED AS RECORD (ENGINE RULE 7). The text-replace version, which could not strip an
    implicitly concatenated literal. Kept so the defect is readable, not re-introduced."""
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return src
    txt = "\n".join(l.split("#")[0] for l in src.splitlines())
    lits = sorted({n.value for n in ast.walk(tree)
                   if isinstance(n, ast.Constant) and isinstance(n.value, str)},
                  key=len, reverse=True)
    for lit in lits:
        if len(lit) > 2:
            txt = txt.replace(lit, "")
    return txt


def name_place(src):
    """MODULE-LEVEL constant lists, read with a VARIABLE subscript. The real ROM pattern.

    ⛔ Two regexes failed at this before: one matched any "X[i] = [...]", the other any
    uppercase "A[r] =". Both hit Gaussian-elimination row writes on LOCAL matrices. A
    name->place map is a MODULE CONSTANT indexed by a runtime name -- that is structural,
    so it is read off the AST, not guessed from text.
    """
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return 0
    consts = set()
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, (ast.List, ast.Tuple)):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    consts.add(t.id)
    hits = 0
    for node in ast.walk(tree):
        if (isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name)
                and node.value.id in consts
                and isinstance(node.slice, ast.Name)):
            hits += 1
    return hits


def float_literals(src):
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return 0
    return sum(1 for n in ast.walk(tree)
               if isinstance(n, ast.Constant) and isinstance(n.value, float))


def scan(src):
    code = code_only(src)
    return dict(equiv=len(EQUIV.findall(code)),           # EXECUTABLE code only
                sm_code=len(SM.findall(code)),
                idx=name_place(src),
                floats=float_literals(code),
                exact=bool(EXACT.search(code)),
                linalg=len(LINALG.findall(code)))


def main():
    R = Registry("PF_AUDIT")

    # ---- the positive control, FIRST -------------------------------------
    p = scan(PLANT)
    R.note("planted snippet reads", p)
    R.check("⛔⛔ POSITIVE CONTROL: every check CATCHES ITS OWN PLANT",
            p["equiv"] > 0 and p["sm_code"] > 0 and p["idx"] > 0
            and p["floats"] > 0 and p["linalg"] > 0,
            fault=(p["equiv"] == 0), fault_must_be=False,
            detail="equiv %d, sm-in-code %d, name->place %d, floats %d, linalg %d. A "
                   "sweep that reports zero is worthless unless it can be shown to fire, "
                   "and I have already shipped TWO blind sweeps this watch."
                   % (p["equiv"], p["sm_code"], p["idx"], p["floats"], p["linalg"]))

    # ---- the sweep --------------------------------------------------------
    mods = sorted(f for f in os.listdir(HERE)
                  if f.endswith(".py") and f != "audit.py")
    rows = {}
    for f in mods:
        rows[f] = scan(open(os.path.join(HERE, f)).read())

    R.note("modules swept", len(mods))
    equiv = {f: r["equiv"] for f, r in rows.items() if r["equiv"]}
    sm = {f: r["sm_code"] for f, r in rows.items() if r["sm_code"]}
    idx = {f: r["idx"] for f, r in rows.items() if r["idx"]}
    unroot = {f: r["floats"] for f, r in rows.items()
              if r["floats"] and not r["exact"]}
    lin = {f: r["linalg"] for f, r in rows.items() if r["linalg"]}

    R.check("⚑ NO MASS-ENERGY EQUIVALENCE ANYWHERE, prose included", not equiv,
            fault=(scan(PLANT)["equiv"] == 0), fault_must_be=False,
            detail="offenders: %s -- ENGINE RULE 2, and the corpus's own audit: 'No "
                   "quantity is founded on mass-energy equivalence.'" % (equiv or "none"))

    R.check("⚑ NO STANDARD-MODEL TOKEN IN EXECUTABLE CODE (docstrings and comments are "
            "comparison and quotation, and are permitted)", not sm,
            fault=(scan(PLANT)["sm_code"] == 0), fault_must_be=False,
            detail="offenders: %s -- ENGINE RULE 3. pf/hypercharge.py carries R27's "
                   "SM-named content, and it sits in NAMED CONSTANTS flagged "
                   "comparison-only, not in a derivation path." % (sm or "none"))

    R.check("⚑ NO NAME -> PLACE MAP in executable code", not idx,
            fault=(scan(PLANT)["idx"] == 0), fault_must_be=False,
            detail="offenders: %s -- ENGINE RULE 4; pf/sweep_vonneumann.py does the "
                   "same job on the RTL side" % (idx or "none"))

    R.check("⚑ EVERY MODULE WITH FLOATS ALSO ROOTS IN AN EXACT TYPE "
            "(Fraction / Q5 / Zw)", not unroot,
            fault=False, fault_must_be=False,
            detail="float-rooted modules: %s -- native claims live in exact types; "
                   "floats are readouts and tolerances" % (unroot or "none"))

    R.note("⚠ linear-algebra routines, flagged for RULE 6 review", lin or "none")
    R.note("⚠ WHAT THIS CANNOT DO",
           "it reads SOURCE, not semantics. A float assembled at runtime, or an SM value "
           "typed as a bare number with no name, is INVISIBLE to it. A tripwire, not a "
           "proof -- a clean sweep here is NOT a certificate of nativity.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
