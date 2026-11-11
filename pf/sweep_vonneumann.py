#!/usr/bin/env python3
"""sweep_vonneumann.py -- FIND EVERY LABEL-INDEXED COMPUTE PATH IN THE REPO.

⛔⛔⛔ CO 110800Z: "you start building von neumann into this and Ima fire you."
   The standing order names the pattern: "NO INDEX. A phase->value table is the error
   that cost 92.9% of a chip. The datum is its own address. If it maps a NAME to a
   PLACE it does not belong."

WHAT COUNTS AS A HIT: a constant array declared in a SYNTHESISABLE module (not a _tb_)
and read with a RUNTIME index. A constant array read by a TESTBENCH is a VECTOR FILE and
is legitimate -- a TB needs an oracle, and the oracle must come from OUTSIDE the DUT.
⇒ THE DISTINCTION IS NOT THE TABLE, IT IS WHO READS IT. That is the whole discrimination
  and getting it wrong in either direction makes the sweep useless.

⚑ POSITIVE CONTROL IS MANDATORY HERE: a sweep that reports zero is worthless unless it
  can be shown to fire. It is run against orbit_engine.sv, which HAS two such tables.
"""
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.gate import Registry                                            # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# ⛔ MY FIRST REGEX WAS (?:\w+\s+)*? AND COULD NOT CROSS A PACKED DIMENSION, so
#   `localparam logic [1:0] NODE_CLASS [0:119]` and EVERY `signed [17:0]` array were
#   INVISIBLE -- and the main gate then PASSED BECAUSE THE SWEEP WAS BLIND.
#   THE MANDATORY POSITIVE CONTROL IS THE ONLY REASON I KNOW. "My search's edge is
#   not the thing's edge" -- standing order, and this is the regex form of it.
ARRAY = re.compile(r"localparam\s+(?:(?:\w+|\[[^\]]*\])\s*)*?(\w+)\s*\[\s*0\s*:\s*(\d+)\s*\]")
R = Registry("PF_VONNEUMANN_SWEEP")


def tracked(ext):
    out = subprocess.run(["git", "ls-files"], cwd=REPO,
                         capture_output=True, text=True, check=True).stdout.split()
    return [f for f in out if f.endswith(ext)]


def strip_comments(s):
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    return "\n".join(l.split("//")[0] for l in s.splitlines())


def instantiated(mods):
    """which module names appear as an INSTANTIATION in some other file's code."""
    live = set()
    for f in tracked(".sv"):
        body = strip_comments(open(os.path.join(REPO, f)).read())
        me = os.path.basename(f)[:-3]
        for m in mods:
            if m == me:
                continue
            if re.search(r"\b%s\b\s+(?:#\s*\(.*?\)\s*)?\w+\s*\(" % re.escape(m),
                         body, re.S):
                live.add(m)
    return live


def classify(body, arr, idx):
    """⛔ THE CRITERION HAS THREE CONDITIONS AND MY FIRST VERSION HAD ONE.

    Both of the first run's "offenders" were FALSE POSITIVES, for DIFFERENT reasons:
      · zclock4  -- every index is a LOOP VARIABLE (`for (int i=0;i<8;i++) SEED0[i]`),
        unrolled at elaboration. Its own header: "THE CONJOIN IS A CONSTANT, AND IT IS
        DERIVED AT ELABORATION, NOT LATCHED." A literal is free -- standing order.
      · zforce_class -- `RHO_A[cls]` where cls is assigned ONE LINE ABOVE off the
        datum's OWN w limbs: cls = (w_b != 0) ? 3 : 2 - |w_a|. A 4-way mux on a 2-bit
        CONTENT-DERIVED select is not a name->place map. Its header says RHO_A/RHO_B
        "were already native -- four values, dyadic scale".
    ⇒ THE SIGNATURE IS NARROWER AND SHARPER: `state <= TABLE[state]`. The next value of
      the state comes OUT OF a table indexed BY the state. That is fetch-execute in one
      line, and it is exactly orbit_engine's `lab_q <= PERM[lab_q]`.
    """
    if re.search(r"(?:genvar|int)\s+%s\b" % re.escape(idx), body):
        return "ELABORATION"            # a loop variable: unrolled, a literal, free
    # does the index get its next value FROM a constant-array read? -> a table walk
    if re.search(r"\b%s\s*<=\s*\w+\s*\[\s*%s\b" % (re.escape(idx), re.escape(idx)),
                 body):
        return "LABEL-WALK"             # ⛔ state <= TABLE[state]
    # assigned combinationally from something that is not a constant-array read?
    m = re.search(r"\b%s\s*=\s*([^;]+);" % re.escape(idx), body)
    if m and not re.search(r"\b[A-Z_][A-Z_0-9]*\s*\[", m.group(1)):
        return "CONTENT-DERIVED"        # a mux on a property of the datum
    return "LABEL-INDEXED"              # an external name selecting a place


def scan():
    """-> {module: [(array, size, index, kind)]} -- every constant-array read, GRADED."""
    hits = {}
    for f in tracked(".sv"):
        name = os.path.basename(f)[:-3]
        if name.startswith("tb_"):
            continue                      # a TB's oracle is not a datapath table
        raw = open(os.path.join(REPO, f)).read()
        body = strip_comments(raw)
        # includes are part of the module's compilation unit
        for inc in re.findall(r'`include\s+"([^"]+)"', body):
            p = os.path.join(REPO, "rtl", inc)
            if os.path.exists(p):
                body += "\n" + strip_comments(open(p).read())
        decl = {m.group(1): int(m.group(2)) + 1 for m in ARRAY.finditer(body)}
        for arr, size in decl.items():
            for idx in re.findall(r"\b%s\s*\[\s*([A-Za-z_]\w*)" % re.escape(arr), body):
                if idx == arr:
                    continue
                hits.setdefault(name, []).append(
                    (arr, size, idx, classify(body, arr, idx)))
    return hits


def main():
    hits = scan()
    sv = tracked(".sv")
    mods = [os.path.basename(f)[:-3] for f in sv]
    live = instantiated(mods)

    R.note("synthesisable modules scanned", len([m for m in mods
                                                 if not m.startswith("tb_")]))
    R.note("modules instantiated by another module", len(live))

    # ---- POSITIVE CONTROL: the sweep must FIND the known-bad one ----------
    oe = hits.get("orbit_engine", [])
    walk = {a for a, _, _, k in oe if k == "LABEL-WALK"}
    R.check("POSITIVE CONTROL: the sweep FINDS orbit_engine's `lab_q <= PERM[lab_q]` "
            "AND its label-indexed NODE_CLASS", walk and len(oe) >= 4,
            fault=not oe, fault_must_be=False,
            detail="; ".join("%s[0:%d] <- %s  %s" % (a, s - 1, i, k)
                             for a, s, i, k in sorted(set(oe)))
                   or "FOUND NOTHING -- the sweep is blind")

    for m in sorted(hits):
        R.note("  %-18s" % m, "; ".join("%s[%d]<-%s %s" % (a, s, i, k)
                                        for a, s, i, k in sorted(set(hits[m]))))

    # ---- THE GATE: no REACHABLE module may hold one ------------------------
    bad = sorted(m for m in hits if m in live
                 and any(k in ("LABEL-WALK", "LABEL-INDEXED") for *_, k in hits[m]))
    R.check("NO INSTANTIATED MODULE MAPS A NAME TO A PLACE "
            "(ELABORATION and CONTENT-DERIVED reads are free and are not counted)",
            not bad,
            fault="orbit_engine" in live, fault_must_be=False,
            detail="offenders: %s" % (bad or "none") +
                   "  |  orbit_engine holds two and is NOT instantiated "
                   "(superseded by orbit_engine_z, which has ZERO constant arrays)")

    unreach = sorted(m for m in hits if m not in live)
    R.note("tables present but UNREACHABLE (kept, per append-only)", unreach)
    R.check("orbit_engine_z -- the live engine -- holds NO constant array at all",
            "orbit_engine_z" not in hits,
            fault="orbit_engine" not in hits, fault_must_be=False,
            detail="and the sweep DOES see orbit_engine's, so this is not blindness")

    return R.report()


if __name__ == "__main__":
    sys.exit(main())
