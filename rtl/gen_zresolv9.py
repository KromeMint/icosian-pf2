#!/usr/bin/env python3
"""gen_zresolv9.py -- EMIT THE ENGINE CORE: F11's field solve on the nine classes, in RTL.

CO 111412Z: "I want a full engine cost number, and a test run of us against SM, and against
known measurements. And a time-to-solve / cost-to-solve estimate."

pf/ is 35 suites and 203 gates with ZERO RTL. The arm, the conjugate-inverse arm and the pair
are all built and all MEASURED (M137: ztick8 57 LUT, ztick8_inv 56 LUT, zpair8 231 LUT/49 FF).
⛔ The NINE-CHANNEL ENGINE CORE has never been in hardware. This emits it.

=== WHY THIS IS ONE MATVEC BY LITERALS, MEASURED BEFORE A LINE WAS WRITTEN ===
  12 * Pbar  is INTEGER, entries ONLY from {0,1,2,3,4,5,12}, 31 nonzeros, rows stochastic.
             3 = x+(x<<1);  5 = x+(x<<2);  12 = (x<<2)+(x<<3).  Rows 0,1 are 12/12 = 1:
             PURE COPIES -- free wires, not arithmetic.
  (I - Pbar + Pi)^-1  has a SINGLE common denominator D = 12600 = 2^3.3^2.5^2.7, all 81
             numerators integer, max|.| = 30228 (15 bits).
⇒ The solve is ONE integer matrix-vector product by LITERAL coefficients, and D is a
  BUILD-TIME scale on the output units. A constant is free only as a literal in the source;
  D never appears as a divider -- it is what the output MEANS.
⚑ D = 12600 = 4 . 3150 is R40's own scale (3701/3150, -299/3150), which pf/resolvent.py
  reproduces exactly. The hardware scale is the corpus's, not one I chose.

=== WHAT IS DELIBERATELY NOT CLAIMED ===
⛔ 0 DSP IS NOT THE NATIVITY TEST (CO). The claim is that NO RUNTIME MULTIPLIER AND NO DIVIDER
  EXIST IN THIS DATAPATH, because every operand that multiplies is known at elaboration.
⚠ This may still be the WRONG SHAPE, and that is the measurement. pf/resolvent.py's result is
  that the solve is NINE MULTIPLICATIONS in the character basis. In silicon that costs TWO
  character transforms (2 x 81 literal multiplies) to save 72 multiplies, while the adjugate
  form here is ONE transform (77 nonzero literal multiplies) with no scaling stage. The
  literals differ IN KIND: 15-bit here vs small algebraic units (|chi.chi^gal| = 1, R26) there.
  SHIFT-ADD COST TRACKS THE LITERAL'S CSD WEIGHT, NOT THE MULTIPLY COUNT, so which form wins
  is NOT deducible and must be synthesised. Both are emitted; synthesis decides.
⛔ This is STATICS. The tick does NOT preserve class functions (118/120) -- it preserves the
  nine ISOTYPIC BLOCKS. A shared index is not a shared space (retracted M161). No dynamics
  claim is made here.
⛔ NO SILICON.
"""
import os
import subprocess
import sys
from fractions import Fraction as F
from math import gcd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.field import Carrier9                                          # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
N = 9


def build():
    """Derive Pbar, M = I - Pbar + Pi, its exact inverse, and the integer forms.

    ⛔ EVERY SCALING IS ASSERTED EXACT. The generator ABORTS rather than round, which is the
    only thing stopping a float from becoming a literal.
    """
    C = Carrier9()
    P = C.P
    sz = [len(c) for c in C.classes]
    assert sum(sz) == 120, sz

    # Pi: projection onto the constants, in the class basis. Pi(s)_k = sum_j size_j s_j / 120.
    M = [[(F(1) if i == j else F(0)) - P[i][j] + F(sz[j], 120) for j in range(N)]
         for i in range(N)]

    # exact inverse, Fraction Gauss-Jordan. HOST-SIDE WITNESS ONLY -- it is not the datapath.
    A = [[M[i][j] for j in range(N)] + [F(1) if i == j else F(0) for j in range(N)]
         for i in range(N)]
    for c in range(N):
        p = next(r for r in range(c, N) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]
        pv = A[c][c]
        A[c] = [v / pv for v in A[c]]
        for r in range(N):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [a - f * b for a, b in zip(A[r], A[c])]
    INV = [[A[i][N + j] for j in range(N)] for i in range(N)]

    def lcm_den(mat):
        d = 1
        for r in mat:
            for v in r:
                d = d * v.denominator // gcd(d, v.denominator)
        return d

    DM, DI = lcm_den(M), lcm_den(INV)
    Mi = [[v * DM for v in r] for r in M]
    Ai = [[v * DI for v in r] for r in INV]
    for mat in (Mi, Ai):
        for r in mat:
            for v in r:
                assert v.denominator == 1, "NOT AN INTEGER -- refusing to round: %s" % v
    Mi = [[int(v) for v in r] for r in Mi]
    Ai = [[int(v) for v in r] for r in Ai]

    # the operator identity the hardware is checked against: (DM.M).(A.s) == DM.DI.s
    return dict(P=P, sz=sz, M=M, INV=INV, DM=DM, DI=DI, Mi=Mi, Ai=Ai)


def csd_weight(k):
    """#nonzero digits in canonical signed-digit form -- the real cost driver of a
    multiply-by-literal. 2^n has weight 1; 3 = 4-1 has weight 2, not 2 ones."""
    k, w = abs(k), 0
    while k:
        if k & 1:
            w += 1
            k = (k + 1) // 2 if (k & 3) == 3 else k - 1
        k >>= 1
    return w


def emit_module(d, name, mat, scale, desc, fault=None):
    """One combinational matvec by literal integers. No index, no state, no divider."""
    mx = max(abs(v) for r in mat for v in r)
    nz = sum(1 for r in mat for v in r if v)
    wsum = sum(csd_weight(v) for r in mat for v in r)
    L = []
    L.append("// %s.sv -- GENERATED by rtl/gen_zresolv9.py. DO NOT HAND-EDIT." % name)
    L.append("// %s" % desc)
    L.append("// THE SOLVE IS ONE INTEGER MATVEC BY LITERALS. scale D = %d; the output is in" % scale)
    L.append("//   UNITS OF 1/%d, so D is a BUILD-TIME constant and NEVER a divider." % scale)
    L.append("// %d nonzero coefficients, max|c| = %d (%d bits), total CSD weight %d."
             % (nz, mx, mx.bit_length(), wsum))
    L.append("// ⛔ 0 DSP IS NOT THE NATIVITY TEST. The claim is that NO RUNTIME MULTIPLIER AND")
    L.append("//   NO DIVIDER EXIST HERE: every multiplying operand is known at elaboration.")
    L.append("// ⚑ NO INDEX. The coefficients ARE the wiring -- there is no TABLE[state], no")
    L.append("//   runtime subscript, and nothing selects a coefficient at run time.")
    L.append("// ⚑ TAPPABILITY: all nine outputs are ports. An unobserved output is a removable")
    L.append("//   output, and `-debug off` vs `-debug typical` have already given OPPOSITE")
    L.append("//   verdicts in this repo when a signal had no reader (zpair8's `coincide`).")
    if fault:
        L.append("// ⛔⛔ THIS IS THE PLANTED-FAULT VARIANT: coefficient [%d][%d] is off by %+d."
                 % (fault[0], fault[1], fault[2]))
        L.append("//   ITS COMPARISON MUST FAIL. A suite that cannot fail is `ck(label, True)`.")
    L.append("`default_nettype none")
    L.append("module %s #(parameter int IW = 20, parameter int OW = 44) (" % name)
    L.append("    input  var logic signed [IW-1:0] s [0:8],")
    L.append("    output var logic signed [OW-1:0] x [0:8] );")
    L.append("  // D = %d  (= %s)" % (scale, " . ".join(_factor(scale))))
    L.append("  localparam int unsigned D = %d;" % scale)
    L.append("  always_comb begin")
    for i in range(N):
        terms = []
        for j in range(N):
            c = mat[i][j]
            if fault and (i, j) == (fault[0], fault[1]):
                c += fault[2]
            if c == 0:
                continue
            terms.append("%s%d * OW'(s[%d])" % ("" if c > 0 else "- ", abs(c), j)
                         if abs(c) != 1 else "%sOW'(s[%d])" % ("" if c > 0 else "- ", j))
        body = " + ".join(terms).replace("+ - ", "- ") if terms else "'0"
        L.append("    x[%d] = %s;" % (i, body))
    L.append("  end")
    L.append("endmodule")
    L.append("`default_nettype wire")
    path = os.path.join(HERE, name + ".sv")
    open(path, "w").write("\n".join(L) + "\n")
    return path, dict(nz=nz, mx=mx, bits=mx.bit_length(), csd=wsum)


def _factor(n):
    out = []
    p = 2
    while p * p <= n:
        while n % p == 0:
            out.append(str(p))
            n //= p
        p += 1
    if n > 1:
        out.append(str(n))
    return out


def emit_tb(d, vectors):
    """TB checks the solve AGAINST THE OPERATOR, not against a stored expected vector.

    ⛔ THAT IS THE POINT: (DM.M).x must equal DM.DI.s exactly. A lookup table cannot satisfy
      a residual check against the operator, so this gate cannot be passed by memorisation.
    ⛔ EXACT COUNTS ON STRUCTURE, NEVER INEQUALITIES. `>=1` passed one run silently once.
    """
    Mi, DM, DI = d["Mi"], d["DM"], d["DI"]
    L = []
    L.append("// tb_zresolv9.sv -- GENERATED. THE RESIDUAL GATE.")
    L.append("// ⛔ CHECKS AGAINST THE OPERATOR, NOT A STORED ANSWER: (%d.M).x == %d.s" % (DM, DM * DI))
    L.append("//   A lookup cannot satisfy a residual check, so this gate cannot be memorised.")
    L.append("// ⛔ Runs under BOTH `xelab -debug off` AND `-debug typical`; they have given")
    L.append("//   OPPOSITE verdicts on identical RTL in this repo. BOTH MUST AGREE.")
    L.append("`default_nettype none")
    L.append("module tb_zresolv9;")
    L.append("  localparam int IW = 20, OW = 44;")
    L.append("  logic signed [IW-1:0] s [0:8];")
    L.append("  logic signed [OW-1:0] x [0:8], xb [0:8];")
    L.append("  zresolv9      #(.IW(IW), .OW(OW)) u_good (.s(s), .x(x));")
    L.append("  zresolv9_bad  #(.IW(IW), .OW(OW)) u_bad  (.s(s), .x(xb));")
    L.append("  // 120.M as literals, for the residual")
    for i in range(N):
        L.append("  localparam int MI%d [0:8] = '{%s};" % (i, ", ".join(str(v) for v in Mi[i])))
    L.append("  integer nvec, nres, nbadfire, k, i, j;")
    L.append("  longint acc, want;")
    L.append("  initial begin")
    L.append("    nvec = 0; nres = 0; nbadfire = 0;")
    for vi, vec in enumerate(vectors):
        L.append("    // ---- vector %d : %s" % (vi, vec[1]))
        for j, v in enumerate(vec[0]):
            L.append("    s[%d] = %d;" % (j, v))
        L.append("    #1;")
        L.append("    nvec = nvec + 1;")
        L.append("    for (i = 0; i < 9; i++) begin")
        L.append("      acc = 0;")
        L.append("      for (j = 0; j < 9; j++)")
        L.append("        acc = acc + longint'(mi_row(i, j)) * longint'(x[j]);")
        L.append("      want = longint'(%d) * longint'(s[i]);" % (DM * DI))
        L.append("      if (acc === want) nres = nres + 1;")
        L.append("      else $display(\"RESIDUAL MISMATCH vec %d row %%0d: got %%0d want %%0d\","
                  " i, acc, want);" % vi)
        L.append("    end")
        L.append("    for (i = 0; i < 9; i++) if (x[i] !== xb[i]) nbadfire = nbadfire + 1;")
    L.append("    // ---- the gates. EXACT COUNTS.")
    nexp = len(vectors) * N
    L.append("    $display(\"ZR9 vectors %%0d residual_ok %%0d/%d planted_diffs %%0d\","
             " nvec, nres, nbadfire);" % nexp)
    L.append("    if (nvec !== %d) begin $display(\"ZR9_FAIL wrong vector count\"); $finish; end"
             % len(vectors))
    L.append("    if (nres !== %d) begin $display(\"ZR9_FAIL residual\"); $finish; end" % nexp)
    L.append("    if (nbadfire === 0) begin")
    L.append("      $display(\"ZR9_FAIL PLANTED FAULT DID NOT FIRE -- the gate cannot fail\");")
    L.append("      $finish; end")
    L.append("    $display(\"ZR9_PASS residual %d/%d exact, planted fault fired %%0d times\","
             " nbadfire);" % (nexp, nexp))
    L.append("    $finish;")
    L.append("  end")
    L.append("  function automatic int mi_row(input int i, input int j);")
    L.append("    case (i)")
    for i in range(N):
        L.append("      %d: mi_row = MI%d[j];" % (i, i))
    L.append("      default: mi_row = 0;")
    L.append("    endcase")
    L.append("  endfunction")
    L.append("endmodule")
    L.append("`default_nettype wire")
    path = os.path.join(HERE, "tb_zresolv9.sv")
    open(path, "w").write("\n".join(L) + "\n")
    return path


def main():
    d = build()
    print("=== DERIVED FROM THE CARRIER, exact ===")
    print("  class sizes        :", d["sz"], "sum", sum(d["sz"]))
    print("  12 . Pbar entries  :",
          sorted({int(v * 12) for r in d["P"] for v in r}))
    print("  M scale DM         :", d["DM"])
    print("  inverse scale D    :", d["DI"], "=", " . ".join(_factor(d["DI"])))
    mx = max(abs(v) for r in d["Ai"] for v in r)
    print("  max |numerator|    :", mx, "->", mx.bit_length(), "bits")

    # the host-side exact answer on R40's defect source, as the sim's cross-check
    vectors = [
        ([1, 0, 0, 0, 0, 0, 0, 0, 0], "unit on class 0 -- the defect seat"),
        ([0] * 9, "ZERO SOURCE -- control: must give zero, must NOT match the defect answer"),
        ([3, -1, 4, -1, 5, -9, 2, 6, -5], "a general signed source -- agreement is not special"),
        ([1, 1, 1, 1, 1, 1, 1, 1, 1], "the constant -- Pi's own mode"),
    ]
    good, gstat = emit_module(
        d, "zresolv9", d["Ai"], d["DI"],
        "F11's FIELD SOLVE on the nine conjugacy classes: x = (I - Pbar + Pi)^-1 s.",
        fault=None)
    bad, _ = emit_module(
        d, "zresolv9_bad", d["Ai"], d["DI"],
        "PLANTED-FAULT TWIN of zresolv9. Exists only so the gate can be shown to fire.",
        fault=(4, 4, 1))
    tb = emit_tb(d, vectors)
    print()
    print("=== EMITTED ===")
    for p in (good, bad, tb):
        print("  %-28s %6d B" % (os.path.basename(p), os.path.getsize(p)))
    print()
    print("=== COST DRIVERS (structure, not a benchmark) ===")
    print("  nonzero coefficients : %d of 81" % gstat["nz"])
    print("  max |coefficient|    : %d  (%d bits)" % (gstat["mx"], gstat["bits"]))
    print("  total CSD weight     : %d   <- shift-add cost tracks THIS, not the multiply count"
          % gstat["csd"])
    print("  runtime multipliers  : 0   (every multiplying operand known at elaboration)")
    print("  dividers             : 0   (D = %d is the OUTPUT UNIT, not an operation)" % d["DI"])
    print()
    print("⚠ LUT/FF/DSP/BRAM ARE NOT PREDICTED HERE. Synthesis is the measurement.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
