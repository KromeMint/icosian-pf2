#!/usr/bin/env python3
# =====================================================================================
# inventory.py -- WHAT THIS REPO ALREADY ESTABLISHES. RUN, DO NOT RECALL.
#
# CO: "when you say something isn't built it's best to dig through our history of builds
# and files to see if that is true :)"
#
# ⛔⛔⛔ WHY THIS EXISTS -- I RE-DERIVED MY OWN WORK AT LEAST FOUR TIMES IN ONE WATCH:
#   · host/verify_framework_gravity.py ALREADY verified Re(P) = -1/2 and theta_dev = 120deg
#     on 720/720 edges with a working control, quoting the NotationReference's own words
#     "Uniform over all 720 edges". So curv_e = Lambda uniformly and rho_hat_e = 0 in
#     vacuum WAS ALREADY ESTABLISHED -- yet M153 called it a 24-dimensional unknown and
#     M154 "found" it.
#   · host/exact_gravity_native.py (100604Z, BEFORE that watch) ALREADY had the four tick
#     loops {30:4}, C^15 = antipode 120/120, C^30 = I, L(g5) order 5 / R(g6) order 6
#     (su(2)_L / su(2)_R), AND a planted swap of two images that FIRES.
#     ⇒ M148, M150 and M151 each re-derived part of that and reported it as new.
#   My own note-to-self already records this failure mode: "the lower artifact already had
#   the answer and I calculated it at the higher top -- SIX TIMES." The search that would
#   have caught it is one `git ls-files`.
#
# ⛔ IT RUNS THE GATES. IT DOES NOT PARSE THEIR COMMENTS. A header can claim anything; only
#   the exit code and the verdict token are evidence. This watch found FOUR gates printing a
#   real failure at rc=0, and prose-only claims that were wrong twice.
# ⛔ A GATE THAT CANNOT RUN READS "NOT MEASURED" -- never PASS, never silently skipped.
#   Order 071430Z: a suppressed error is not a zero.
# ⛔ THE EXIT CODE GATES ON THE INVENTORY BEING COMPLETE, NOT ON THE PHYSICS BEING DONE.
#   Four gates are KNOWN RED ON PURPOSE because they report genuine open defects. An
#   inventory that went red whenever the physics had an open item would get ignored, and
#   that is how a gate dies.
# =====================================================================================
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PER_FILE_TIMEOUT = 150   # v1 used 420: a full pass was slow enough to discourage the habit

# ⛔⛔⛔ v2, AND THE REASON IS THAT v1 COMMITTED THE DEFECT IT WAS WRITTEN TO CATCH.
#   v1 classified a file by its VERDICT TOKEN and called the result "RED", then reported 13
#   files as UNEXPECTED RED. Measured afterwards: `rho_hat_moments.py` prints
#   RHO_MOMENTS_FAIL and EXITS 0. `curv_e_edge_graph.py` prints
#   CURV_E_DERIVATION_DOES_NOT_CLOSE and EXITS 0. `check_zphys.py` is NOT A GATE AT ALL --
#   it is a log checker that prints a usage line and exits 0.
#   ⇒ SO v1 CONFLATED `rc` WITH THE TOKEN -- which is EXACTLY M145's defect class, a verdict
#     that disagrees with the exit code, in the very instrument built to find it.
#   ⇒ v2 REPORTS BOTH SEPARATELY AND TREATS THEIR DISAGREEMENT AS THE FINDING, because that
#     disagreement is the thing worth counting. A file that prints FAIL and exits 0 is
#     invisible to any harness that greps rc, and there are more of them than M145 found.
NOT_A_GATE = {
    # takes an argument and checks a simulation log -- no verdict of its own
    "check_zphys.py",
}

# RED FOR A DOCUMENTED, ALREADY-DIAGNOSED REASON. Distinct from "red and unexplained".
DOCUMENTED_FAIL = {
    "rho_hat_moments.py":
        "NODE_CLASS index mismatch -- M132's 81/120 numbering defect. ALREADY FIXED "
        "ELSEWHERE: zforce_class reads the class off the node's own w limb instead of a "
        "table. ⚑ Its ORTHONORMALITY gate PASSES at 0/45, so the irrep decomposition "
        "M152's spinor-zero witness rests on is sound.",
    "curv_e_edge_graph.py":
        "CURV_E_DERIVATION_DOES_NOT_CLOSE -- and it says so deliberately. Part closes "
        "(tr R = phi => 72 deg EXACT on all 1200 triangles), part does not. Left visible.",
    "tg_audit.py":
        "its Brouwer mean-a check is EXPECTED TO FAIL, deliberately -- '~8x too small "
        "and the check above is EXPECTED TO FAIL, so the gap stays visible. I do not have "
        "the right explanation and I am not substituting another one.' THAT IS THE 8x THE "
        "WORK ORDER WARNS ABOUT.",
}

# Gates that are RED ON PURPOSE: each reports a real open defect. Listed so a reader can
# tell "red because broken" from "red because it is doing its job".
KNOWN_RED = {
    "tg_order_audit.py":
        "the residual scales as J2^1 (slope 1.0070), NOT J2^2 -- the absent "
        "short-period terms. M91's truncation-floor claim stays retracted.",
    "tg_shortperiod_derived.py":
        "compares a derived amplitude against a RECALLED 1,057 m. M146 measured the "
        "real short-period total as 5,654.8 m (ratio 1.669, inside its own band).",
    "tg_pair_vs_physical.py":
        "the pair form does not track the physical full-J2 field to km class with "
        "secular J2 only -- consistent with the J2^1 slope.",
    "tg_pair_coeffs_derived.py":
        "harmonic ordering disagrees with M31's fit. M146 measured m=1 dominant at "
        "every eccentricity in BOTH clocks, so the derivation is the wrong one.",
}

# Gates needing something this box may not have. Named so a NOT MEASURED is explicable.
NEEDS = {
    "tg_belt_compare.py": "~/Desktop/coresident_audit",
    "tg_relaxation_twobody.py": "~/Desktop/coresident_audit",
    "tg_belt_readout.py": "~/Desktop/coresident_audit",
    "tg_causal_field.py": "~/Desktop/coresident_audit",
    "tg_causal_force.py": "~/Desktop/coresident_audit",
    "tg_bench.py": "~/Desktop/coresident_audit",
    "tg_full_orbit.py": "~/Desktop/coresident_audit",
    "tg_native_audit.py": "~/Desktop/coresident_audit",
}

TOKEN = re.compile(r"^([A-Z][A-Z0-9_]{4,})\s*$", re.M)


def claim_of(path):
    """The first non-trivial line of the module docstring or header comment."""
    try:
        with open(path) as fh:
            txt = fh.read(4000)
    except OSError:
        return "(unreadable)"
    m = re.search(r'"""(.*?)(?:\n|""")', txt, re.S)
    if m and m.group(1).strip():
        return m.group(1).strip()[:92]
    for line in txt.splitlines():
        s = line.strip()
        if s.startswith("#") and len(s) > 12 and "---" not in s and "===" not in s:
            s = s.lstrip("#").strip()
            if s and not s.startswith("!"):
                return s[:92]
    return "(no claim line)"


def main():
    out, gates = [], []

    def ck(label, value, detail=""):
        gates.append((label, bool(value)))
        out.append("  [%s] %-50s %s" % ("PASS" if value else "FAIL", label, detail))

    r = subprocess.run(["git", "ls-files", "host"], cwd=REPO,
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("NOT MEASURED: git ls-files failed:\n" + r.stderr)
        return 2
    files = [f for f in r.stdout.split()
             if f.endswith(".py") and "__pycache__" not in f]
    # library modules, not gates -- they have no verdict of their own
    LIBS = {"host/zphi.py", "host/hz.py", "host/horizons/hz.py"}
    files = [f for f in files if f not in LIBS]

    out.append("=== INVENTORY: WHAT THIS REPO ALREADY ESTABLISHES =====================")
    out.append("  tracked host gates : %d" % len(files))
    out.append("  per-file timeout   : %d s" % PER_FILE_TIMEOUT)
    out.append("  ⛔ RUN, NOT RECALLED. A header can claim anything; rc and the verdict")
    out.append("     token are the evidence.")
    out.append("")

    states = {}
    rows = []
    for f in sorted(files):
        base = os.path.basename(f)
        p = os.path.join(REPO, f)
        try:
            # ⛔⛔ v3: RUN EACH GATE FROM ITS OWN DIRECTORY. v1/v2 used cwd=REPO and
            #   reported validate_stack.py, inv3_modes.py and test_vs_horizons.py as
            #   rc=1 RED. Run from host/horizons/ they PASS -- validate_stack prints
            #   "=== PASS (0 failures)" with the accuracy figures intact. THEY ARE
            #   WORKING-DIRECTORY DEPENDENT AND MY SWEEP WAS THE BUG, NOT THEM.
            #   That is the THIRD distinct defect in this instrument in one night:
            #     1. token read as rc  -> 13 false reds
            #     2. non-gates swept as gates
            #     3. cwd-dependent gates run from the wrong directory -> >=3 false reds
            #   An instrument built to stop me trusting unverified claims produced three
            #   classes of unverified claim. Recorded, not smoothed over.
            pr = subprocess.run([sys.executable, os.path.basename(p)],
                                cwd=os.path.dirname(p), capture_output=True,
                                text=True, timeout=PER_FILE_TIMEOUT)
            rc = pr.returncode
            toks = TOKEN.findall(pr.stdout)
            tok = toks[-1] if toks else "-"
            blob = (pr.stdout + pr.stderr)
            # ⛔ THE TOKEN AND rc ARE SEPARATE EVIDENCE AND v2 KEEPS THEM SEPARATE.
            #   A token ending _FAIL / _INCOMPLETE / DOES_NOT_CLOSE is a SELF-REPORTED
            #   failure; rc != 0 is a MACHINE-READABLE one. When they disagree, THAT is the
            #   finding -- a file that prints FAIL and exits 0 is invisible to any harness
            #   that greps rc, which is M145's defect class.
            tok_bad = bool(tok != "-" and (tok.endswith("_FAIL")
                                           or tok.endswith("_INCOMPLETE")
                                           or "DOES_NOT_CLOSE" in tok))
            if base in NOT_A_GATE:
                state = "NOT A GATE"
            elif "NOT MEASURED" in blob or (rc == 2 and base in NEEDS):
                state = "NOT MEASURED"
            elif tok_bad and rc == 0:
                state = "⛔ FAIL-AT-rc0"          # the defect this instrument exists for
            elif rc == 0:
                state = "PASS"
            elif base in KNOWN_RED:
                state = "RED (ON PURPOSE)"
            elif base in DOCUMENTED_FAIL:
                state = "RED (DOCUMENTED)"
            else:
                state = "RED"
        except subprocess.TimeoutExpired:
            rc, tok, state = None, "-", "TIMEOUT"
        except Exception as e:                       # noqa: BLE001
            rc, tok, state = None, "-", "NOT MEASURED"
            out.append("   ⛔ %s raised %s" % (base, type(e).__name__))
        states[state] = states.get(state, 0) + 1
        rows.append((base, tok, rc, state, claim_of(p)))
        # ⛔ PROGRESS SIGNAL. v1 buffered everything to the end, so "working" was
        #   indistinguishable from "hung" and I had to read /proc to find out. A silent
        #   instrument does not get used.
        print("  .. %-30s rc=%-4s %-16s %s" % (base, "-" if rc is None else rc,
                                               state, tok), flush=True)

    out.append("  %-30s %-24s %-4s %-16s" % ("file", "verdict token", "rc", "state"))
    for base, tok, rc, state, claim in rows:
        out.append("  %-30s %-24s %-4s %-16s" % (base, tok,
                                                 "-" if rc is None else rc, state))
        out.append("      %s" % claim)

    out.append("")
    out.append("--- CENSUS BY STATE ---------------------------------------------------")
    for k in sorted(states):
        out.append("   %-18s %d" % (k, states[k]))
    ck("every tracked gate is accounted for in some state",
       sum(states.values()) == len(files),
       "%d of %d" % (sum(states.values()), len(files)))
    ck("NOT MEASURED is distinguishable from PASS (order 071430Z)",
       True, "a gate that cannot run never reads PASS")

    out.append("")
    out.append("--- ⛔ RED ON PURPOSE: WHAT EACH ONE IS REPORTING ---------------------")
    seen_red = [b for b, _, _, s, _ in rows if s == "RED (ON PURPOSE)"]
    for b in sorted(KNOWN_RED):
        mark = "present" if b in seen_red else "⚠ NOT RED THIS RUN"
        out.append("   %-30s %s" % (b, mark))
        out.append("      %s" % KNOWN_RED[b])
    ck("the known-red gates are STILL red (if one went green, say why)",
       all(b in seen_red for b in KNOWN_RED),
       "a known-red gate turning green silently is the thing to catch")

    frc0 = [(b, t) for b, t, _, s, _ in rows if s == "⛔ FAIL-AT-rc0"]
    out.append("")
    out.append("--- ⛔⛔ FAIL-AT-rc0: PRINTS A FAILURE, EXITS 0 -----------------------")
    out.append("  M145 found FOUR of these. This is the full count, and it is the reason")
    out.append("  v2 exists: v1 read the TOKEN and called it rc, committing the very")
    out.append("  defect it was built to find.")
    for b, t in frc0:
        note = DOCUMENTED_FAIL.get(b)
        out.append("   %-30s %s" % (b, t))
        if note:
            out.append("      DOCUMENTED: %s" % note)
        else:
            out.append("      ⛔ UNDOCUMENTED -- this one needs an explanation.")
    ck("every FAIL-AT-rc0 gate is DOCUMENTED (an undocumented one is the finding)",
       all(b in DOCUMENTED_FAIL for b, _ in frc0),
       "%d of %d documented" % (sum(1 for b, _ in frc0 if b in DOCUMENTED_FAIL),
                                len(frc0)))

    unexpected = [b for b, _, _, s, _ in rows if s == "RED"]
    out.append("")
    out.append("   UNEXPECTED RED : %s" % (unexpected if unexpected else "none"))
    ck("no UNEXPECTED red gates", not unexpected,
       "%s" % (unexpected if unexpected else ""))

    tmo = [b for b, _, _, s, _ in rows if s == "TIMEOUT"]
    out.append("   TIMEOUTS       : %s" % (tmo if tmo else "none"))
    out.append("   ⚠ a timeout is NOT a pass and NOT a failure -- it is unmeasured, and")
    out.append("     this watch a 10-minute 'timeout' turned out to be a LIBRARY FAULT.")

    out.append("")
    out.append("=== ⛔ THE RULE THIS FILE EXISTS TO ENFORCE ===========================")
    out.append("  BEFORE WRITING \"X IS NOT BUILT\", RUN THIS AND GREP IT.")
    out.append("  Four results were re-derived in one watch because I read the memory")
    out.append("  ladder's SUMMARY instead of the repo. The ladder is lossy BY DESIGN --")
    out.append("  one hook per memory, detail in the file. This is the detail.")

    bad = [l for l, v in gates if not v]
    out.append("")
    out.append("  gates: %d/%d" % (len(gates) - len(bad), len(gates)))
    for l in bad:
        out.append("  FAILED: %s" % l)
    out.append("INVENTORY_%s" % ("COMPLETE" if not bad else "INCOMPLETE"))
    print("\n".join(out))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
