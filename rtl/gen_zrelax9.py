#!/usr/bin/env python3
"""gen_zrelax9.py -- EMIT THE ENGINE CORE AS A SHIFT-ONLY RELAXATION. No divider, no
non-power-of-two scale, 8-bit literals instead of 15.

CO 120230Z: "lets take our current version, full manip stack, into rtl and see what she do."

=== WHY THIS SHAPE, AND WHOSE TWO HINTS FORCED IT ===
rtl/zresolv9.sv solved the same equation as ONE COMBINATIONAL 9x9 MATVEC with 15-bit literals
on 44-bit words and measured 12,736 LUT / 2,523 CARRY8. CO: "carry 8 means you are doing math
outside of our native structure." Then: "It can be a pure shift at ^4 tho, no? Also, any
phi^2 = phi+1."
Both hints MEASURED, and together they relocate the whole problem:
  1. 4<p,q> is INTEGER in Z[phi] on ALL 14,400 pairs -- denominators {1} only. 4 = 2^2.
     ⇒ THE CARRIER IS PURE-SHIFT AT ^4. Its own normalisation is a power of two.
  2. phi^2 = phi+1 handles every power of phi. But units of Z[phi] are +-phi^n with norm
     +-1, so m = 2^k . unit requires N(m) = +-4^k. N(3)=9, N(5)=25, N(7)=49: NONE.
     ⇒ NO REFORMULATION IN THE CARRIER'S FIELD TURNS /3, /5 OR /7 INTO A SHIFT. A proof,
       not a failed search.
  3. And Pbar^k does not cancel: its denominator is exactly 2^(2k).3^k for every k tested.
⇒⇒ THEREFORE THE 3/5/7 WERE NEVER IN THE GEOMETRY. They entered from two things I CHOSE:
   AVERAGING by the valence 12 = 4.3, and the RECIPROCALS tau = 1/(1-mu). Neither is a
   carrier operation. THIS MODULE STOPS DOING EITHER.

=== THE OPERATOR, MEASURED BEFORE A LINE WAS WRITTEN ===
    A = 120.I - 120.Pbar + 120.Pi      ALL INTEGER
    entries drawn from [-108,-30,-20,-18,-9,-8,0,1,2,12,20,30,82,110,121,132]
    ⇒ 8 BITS SIGNED, against zresolv9's 15.
    120.Pbar = 10 . (sum over the twelve) -- integer, because the SUM is integer and only
    the MEAN was not. 120 = (x<<7) - (x<<3): scaling the source is two shifts and a subtract.

=== THE ITERATION ===
    x <- x + ((b - A.x) >> k)        b = 120.s
Every operation is an integer add, an integer multiply by a fits literal, or a right shift.
NO DIVIDER. NO NON-POWER-OF-TWO SCALE. The state is the corpus's node form exactly: integers
plus one power-of-two scale, the fractional point a shift at readout.
HOST-MEASURED convergence (exact Fractions, 9 classes, unit source):
    k=8 -> 1e-9 in 203 iters | k=9 -> 415 | k=10 -> 839 | k=11 -> 1687
    CONTROL: k=1 and k=2 DIVERGE (7.7e+111, 3.0e+93) -- so convergence is not vacuous.

=== ⚠ THE REAL COST, DECLARED ===
Richardson converges TOWARD the answer and never lands on the exact rational 14909/12600. So
this trades EXACT-BUT-NEEDS-A-DIVIDER for SHIFT-ONLY-BUT-APPROXIMATE-TO-N-BITS. In fixed-width
hardware the exact rational was never deliverable anyway -- which means zresolv9 spent 2,523
carry chains protecting an exactness silicon cannot hold. THAT was the error.
⛔ 0 DSP IS NOT THE TEST. Carries are EXPECTED and BUDGETED (the ALU spec spends 144 integer
  adds per tick). The claim is narrower and checkable: no divider, no non-power-of-two scale,
  8-bit literals, and ONE REUSED MATVEC instead of 81 wide products at once.
⛔ STATICS only -- the tick does not preserve class functions (118/120).
⛔ NO SILICON.
"""
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.field import Carrier9                                          # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
N = 9


def build():
    """THE NATIVE OPERATOR: 12I - 12.Pbar, where 12.Pbar IS THE INCIDENCE OF THE TWELVE
    TRANSLATIONS ON THE NINE CLASSES -- entries {0,1,2,3,4,5,12}, EVERY ROW SUMMING TO 12.

    ⛔⛔⛔ CORRECTED 120300Z ON THE CO'S CALL. This function first returned
      A = 120I - 120.Pbar + 120.Pi: 77 nonzeros, max |entry| 132 (8 bits), CSD weight 141.
      He said: "linear adders, eh?" and then, when I claimed the class basis had destroyed
      the group action: "NO IT DOES NOT. When we derive the 9 classes, the original group
      action is STILL AVAILABLE."
      HE IS RIGHT. The nine classes ARE orbits of the group action -- deriving them carries
      it, it does not destroy it. 12.Pbar[c][d] = #{s in S : class(n.s) = d} is a COUNT of
      how many of the twelve translations carry class c to class d, so EVERY ROW IS A
      12-WAY FAN-IN, not a multiply. Rows 0 and 1 are 12x(a single class): PURE WIRES.
      Every coefficient has CSD <= 2: 1=wire, 2=<<1, 3=(<<1)+1, 4=<<2, 5=(<<2)+1,
      12=(<<3)+(<<2).
      THE 120 AND THE 10 WERE MINE. I scaled the group action into opaque literals and then
      called the literals native.
    ⚑ AND Pi IS UNNECESSARY. It existed only to make the operator invertible on the constant
      mode, and THE PHYSICAL SOURCE NEVER HAS ONE -- R40's defect source is e_defect - u,
      mean-free by construction. Dropping Pi and requiring a mean-free source gives the
      EXACT PHYSICAL ANSWER 3701/3150 (R40's defect, which pf/resolvent.py reproduces),
      where the 120I form gave 14909/12600 -- an artifact of my non-physical unit source.
    ⇒ MEASURED: 31 nonzeros vs 77, max entry 12 (4 bits) vs 132 (8), CSD 49 vs 141,
      convergence k=4 in 123 iters vs k=8 in 203. Better on every axis at once.
    """
    C = Carrier9()
    P = C.P
    sz = [len(c) for c in C.classes]
    assert sum(sz) == 120, sz
    T = [[P[i][j] * 12 for j in range(N)] for i in range(N)]
    for r in T:
        for v in r:
            assert v.denominator == 1, "NOT AN INTEGER -- refusing to round: %s" % v
        assert sum(r) == 12, "every row must be a 12-way fan-in, got %s" % sum(r)
    T = [[int(v) for v in r] for r in T]
    # the operator applied as: r = b - (12.x - T.x) = b - 12.x + T.x
    return T, sz


def csd(k):
    """nonzero canonical-signed-digit count -- the real cost driver of a literal multiply."""
    k, w = abs(k), 0
    while k:
        if k & 1:
            w += 1
            k = (k + 1) // 2 if (k & 3) == 3 else k - 1
        k >>= 1
    return w


def emit(A, name, fault=None):
    mx = max(abs(v) for r in A for v in r)
    nz = sum(1 for r in A for v in r if v)
    wsum = sum(csd(v) for r in A for v in r)
    L = []
    L.append("// %s.sv -- GENERATED by rtl/gen_zrelax9.py. DO NOT HAND-EDIT." % name)
    L.append("// F11's nine-class field solve as a SHIFT-ONLY RELAXATION:")
    L.append("//     x <- x + ((b - A.x) >> K),   b = 12.s,   A = 12I - 12.Pbar")
    L.append("// ⚑ 12.Pbar IS THE INCIDENCE OF THE TWELVE TRANSLATIONS ON THE NINE")
    L.append("//   CLASSES: every row sums to 12, so every row is a 12-WAY FAN-IN, not")
    L.append("//   a multiply. Rows 0,1 are pure wires. Every coefficient has CSD <= 2.")
    L.append("// ⛔ THE 120 AND THE 10 IN THE FIRST VERSION WERE MINE. The group action")
    L.append("//   is STILL AVAILABLE in the class basis -- I had scaled it away.")
    L.append("// NO DIVIDER. NO NON-POWER-OF-TWO SCALE. %d nonzero coefficients, max|c| = %d"
             % (nz, mx))
    L.append("//   (%d bits), total CSD weight %d. zresolv9's literals were 15 bits."
             % (mx.bit_length(), wsum))
    L.append("// ⚑ The state is the corpus's node form: INTEGERS + ONE POWER-OF-TWO SCALE.")
    L.append("//   FW fractional bits IS the 2^-s the ALU spec describes; readout is a shift.")
    L.append("// ⛔ 0 DSP IS NOT THE TEST. Carries are expected and BUDGETED (144 int-adds per")
    L.append("//   tick in the spec). The claim: no divider, no non-power-of-two scale,")
    L.append("//   8-bit literals, ONE REUSED matvec instead of 81 wide products at once.")
    L.append("// ⚑ NO INDEX: coefficients are WIRING. The counter is an iteration BUDGET and")
    L.append("//   addresses nothing. ⚑ TAPPABILITY: residual, count and flag are PORTS --")
    L.append("//   the residual is the ONLY on-chip witness that it is converging.")
    if fault:
        L.append("// ⛔⛔ PLANTED-FAULT TWIN: A[%d][%d] is off by %+d. Its fixed point MUST differ."
                 % fault)
    L.append("`default_nettype none")
    L.append("module %s #(parameter int IW = 12, parameter int FW = 20," % name)
    L.append("                parameter int K = 4, parameter int MAXIT = 400) (")
    L.append("    input  var logic clk, rst, start,")
    L.append("    input  var logic signed [IW-1:0]      s   [0:8],   // the nine class sources")
    L.append("    output var logic signed [IW+FW-1:0]   x   [0:8],   // integers over 2^FW")
    L.append("    output var logic signed [IW+FW+8-1:0] res [0:8],   // b - A.x, the witness")
    L.append("    output var logic [15:0]               iters,")
    L.append("    output var logic                      converged );")
    L.append("  localparam int W = IW + FW;")
    L.append("  localparam int RW = W + 8;")
    L.append("  // b = 12.s = (s<<3) + (s<<2), then placed at the binary point")
    L.append("  logic signed [RW-1:0] b [0:8];")
    L.append("  always_comb for (int i = 0; i < 9; i++)")
    L.append("    b[i] = (RW'(s[i]) <<< (FW + 3)) + (RW'(s[i]) <<< (FW + 2));  // 12 = 8 + 4")
    L.append("  logic signed [RW-1:0] r [0:8];")
    L.append("  always_comb begin")
    for i in range(N):
        terms = []
        for j in range(N):
            c = (12 if i == j else 0) - A[i][j]
            if fault and (i, j) == (fault[0], fault[1]):
                c += fault[2]
            if c == 0:
                continue
            w = "RW'(x[%d])" % j
            terms.append(("%s%d * %s" % ("" if c > 0 else "- ", abs(c), w))
                         if abs(c) != 1 else ("%s%s" % ("" if c > 0 else "- ", w)))
        body = " + ".join(terms).replace("+ - ", "- ") if terms else "'0"
        L.append("    r[%d] = b[%d] - (%s);" % (i, i, body))
    L.append("  end")
    L.append("  always_comb for (int i = 0; i < 9; i++) res[i] = r[i];")
    L.append("  // the only state: nine integers and the iteration budget")
    L.append("  logic [15:0] cnt;")
    L.append("  // ⛔⛔⛔ THE CONVERGENCE TEST IS A BIT TEST, NOT A SUBTRACTION.")
    L.append("  //   My first version built a max-magnitude reduction as a SEQUENTIAL")
    L.append("  //   always_comb loop: 18 chained RW-bit compares. MEASURED COST: 126 of")
    L.append("  //   370 CARRY8 (34%) and a 63-LOGIC-LEVEL critical path into converged_reg,")
    L.append("  //   WNS -5.895 at 10 ns = 62.9 MHz -- while the actual solver datapath sat")
    L.append("  //   at 16 levels with +5.659 ns slack. A STATUS BIT WAS THROTTLING THE")
    L.append("  //   MACHINE 3.7x AND COSTING MORE CARRIES THAN THE STATE UPDATE (36).")
    L.append("  // ⇒ |r| <= 2^K asks only whether r fits in K+1 signed bits, i.e. whether")
    L.append("  //   every bit above K equals the sign. That is an XOR against the sign bit")
    L.append("  //   then a NOR: ZERO CARRIES, LOG DEPTH. No magnitude is ever formed.")
    L.append("  logic [8:0] fits;")
    L.append("  always_comb")
    L.append("    for (int i = 0; i < 9; i++)")
    L.append("      fits[i] = ~|(r[i][RW-1:K] ^ {(RW-K){r[i][RW-1]}});")
    L.append("  always_ff @(posedge clk) begin")
    L.append("    if (rst || start) begin")
    L.append("      for (int i = 0; i < 9; i++) x[i] <= '0;")
    L.append("      cnt <= '0; converged <= 1'b0;")
    L.append("    end else if (!converged && cnt < MAXIT[15:0]) begin")
    L.append("      for (int i = 0; i < 9; i++) x[i] <= x[i] + W'(r[i] >>> K);")
    L.append("      cnt <= cnt + 1'b1;")
    L.append("      // ⛔ THE RESIDUAL FLOOR IS THE STEP QUANTUM 2^K, BY CONSTRUCTION:")
    L.append("      //   once |r| < 2^K the shift r>>>K truncates to zero and x stops.")
    L.append("      //   My first gate demanded mag<=1 and was UNREACHABLE: the sim")
    L.append("      //   stalled at 253 (= 2^8 = K) with the ANSWER ALREADY CORRECT to")
    L.append("      //   3.5e-5. The design was right; the CRITERION was unphysical.")
    L.append("      if (&fits) converged <= 1'b1;")
    L.append("    end")
    L.append("  end")
    L.append("  always_comb iters = cnt;")
    L.append("endmodule")
    L.append("`default_nettype wire")
    p = os.path.join(HERE, name + ".sv")
    open(p, "w").write("\n".join(L) + "\n")
    return p, dict(nz=nz, mx=mx, bits=mx.bit_length(), csd=wsum)


def emit_tb(A, sz, IW=12, FW=20, K=4, MAXIT=600):
    """The TB checks against THE OPERATOR, not a stored answer, and carries THREE controls.

    ⛔ A lookup cannot satisfy a residual check, so this gate cannot be passed by memorisation.
    ⛔ EXACT COUNTS on structure; `===` not inequalities, except the residual magnitude which
      is a CONVERGENCE threshold and is stated as such.
    """
    L = []
    L.append("// tb_zrelax9.sv -- GENERATED. THE RESIDUAL IS THE GATE.")
    L.append("// ⛔ Checks b - A.x against THE OPERATOR, never a stored vector.")
    L.append("// ⛔ THREE CONTROLS, ALL MUST FIRE:")
    L.append("//   1. DIVERGENCE: K=0 (step 1) must blow up. Host measured 7.0e+91.")
    L.append("//   2. PLANTED FAULT: zrelax9_bad's fixed point must differ.")
    L.append("//   3. ZERO SOURCE: must sit at zero and must NOT match the unit-source answer.")
    L.append("// ⛔ Runs under BOTH `xelab -debug off` AND `-debug typical` -- they have given")
    L.append("//   OPPOSITE verdicts on identical RTL in this repo. BOTH MUST AGREE.")
    L.append("`default_nettype none")
    L.append("module tb_zrelax9;")
    L.append("  localparam int IW = %d, FW = %d, K = %d, MAXIT = %d;" % (IW, FW, K, MAXIT))
    L.append("  localparam int W = IW + FW, RW = W + 8;")
    L.append("  logic clk = 0, rst = 1, start = 0;")
    L.append("  always #5 clk = ~clk;")
    L.append("  logic signed [IW-1:0] s [0:8];")
    L.append("  logic signed [W-1:0]  xg [0:8], xb [0:8], xd [0:8];")
    L.append("  logic signed [RW-1:0] rg [0:8], rb [0:8], rd [0:8];")
    L.append("  logic [15:0] ig, ib, id_;")
    L.append("  logic cg, cb, cd;")
    L.append("  zrelax9     #(.IW(IW),.FW(FW),.K(K),  .MAXIT(MAXIT)) u_g")
    L.append("    (.clk,.rst,.start,.s,.x(xg),.res(rg),.iters(ig),.converged(cg));")
    L.append("  zrelax9_bad #(.IW(IW),.FW(FW),.K(K),  .MAXIT(MAXIT)) u_b")
    L.append("    (.clk,.rst,.start,.s,.x(xb),.res(rb),.iters(ib),.converged(cb));")
    L.append("  zrelax9     #(.IW(IW),.FW(FW),.K(0),  .MAXIT(60))    u_d")
    L.append("    (.clk,.rst,.start,.s,.x(xd),.res(rd),.iters(id_),.converged(cd));")
    L.append("  integer i, ndiff;")
    L.append("  longint meanchk;")
    L.append("  longint mg, md;")
    L.append("  initial begin")
    L.append("    for (i = 0; i < 9; i++) s[i] = 0;")
    L.append("    @(negedge clk); rst = 0;")
    L.append("    // ---- ZERO SOURCE: must stay at zero")
    L.append("    repeat (50) @(posedge clk);")
    L.append("    mg = 0;")
    L.append("    for (i = 0; i < 9; i++) if (xg[i] !== 0) mg = mg + 1;")
    L.append("    if (mg !== 0) begin $display(\"ZR_FAIL zero source moved\"); $finish; end")
    L.append("    $display(\"ZERO SOURCE ok: all nine stay at zero\");")
    L.append("    // ---- UNIT SOURCE on class 0")
    # ⛔ THE SOURCE MUST BE MEAN-FREE: without Pi the operator is SINGULAR on the
    #   constant mode, so a raw unit source drifts along the kernel and never converges.
     #  Measured exactly that way, in BOTH -debug modes, before this fix.
    L.append("    // ⛔ MEAN-FREE SOURCE REQUIRED. Dropping Pi leaves the operator SINGULAR")
    L.append("    //   on the constant mode; a raw unit source DRIFTS ALONG THE KERNEL and")
    L.append("    //   never converges -- measured in BOTH -debug modes before this fix.")
    L.append("    //   This is R40's defect source e_defect - u, mean-free by construction.")
    L.append("    rst = 1; @(posedge clk); rst = 0;")
    L.append("    s[0] = %d;" % (120 - 1))
    for _i in range(1, 9):
        L.append("    s[%d] = -1;" % _i)
    L.append("    meanchk = 0;")
    for _i in range(9):
        L.append("    meanchk = meanchk + %d * s[%d];" % (sz[_i], _i))
    L.append("    if (meanchk !== 0) begin")
    L.append("      $display(\"ZR_FAIL source NOT mean-free: %0d\", meanchk); $finish; end")
    L.append("    $display(\"source mean-free: sum size.s = %0d\", meanchk);")
    L.append("    repeat (MAXIT + 20) @(posedge clk);")
    L.append("    mg = 0;")
    L.append("    for (i = 0; i < 9; i++) begin")
    L.append("      if (rg[i] > mg)  mg = rg[i];")
    L.append("      if (-rg[i] > mg) mg = -rg[i];")
    L.append("    end")
    L.append("    md = 0;")
    L.append("    for (i = 0; i < 9; i++) begin")
    L.append("      if (rd[i] > md)  md = rd[i];")
    L.append("      if (-rd[i] > md) md = -rd[i];")
    L.append("    end")
    L.append("    ndiff = 0;")
    L.append("    for (i = 0; i < 9; i++) if (xg[i] !== xb[i]) ndiff = ndiff + 1;")
    L.append("    $display(\"ZR converged=%0d iters=%0d max|res|=%0d  planted_diffs=%0d"
              "  diverge_max|res|=%0d\", cg, ig, mg, ndiff, md);")
    L.append("    for (i = 0; i < 9; i++) $display(\"   x[%0d] = %0d / 2^%0d\", i, xg[i], FW);")
    L.append("    // ---- the gates. EXACT where structural.")
    L.append("    if (cg !== 1'b1) begin")
    L.append("      $display(\"ZR_FAIL did not converge in MAXIT\"); $finish; end")
    L.append("    if (mg > (1 <<< K)) begin")
    L.append("      $display(\"ZR_FAIL residual above the step quantum 2^K\"); $finish; end")
    L.append("    if (ndiff === 0) begin")
    L.append("      $display(\"ZR_FAIL PLANTED FAULT DID NOT FIRE\"); $finish; end")
    L.append("    if (md <= mg) begin")
    L.append("      $display(\"ZR_FAIL DIVERGENCE CONTROL DID NOT FIRE: K=0 should blow up\");")
    L.append("      $finish; end")
    L.append("    $display(\"ZR_PASS converged in %0d iters, residual %0d, plant fired on %0d"
              " of 9, K=0 control diverged to %0d\", ig, mg, ndiff, md);")
    L.append("    $finish;")
    L.append("  end")
    L.append("endmodule")
    L.append("`default_nettype wire")
    p = os.path.join(HERE, "tb_zrelax9.sv")
    open(p, "w").write("\n".join(L) + "\n")
    return p


def main():
    A, sz = build()
    good, st = emit(A, "zrelax9")
    bad, _ = emit(A, "zrelax9_bad", fault=(4, 4, 1))
    tb = emit_tb(A, sz)
    print("=== DERIVED FROM THE CARRIER, exact ===")
    print("  class sizes        :", sz, "sum", sum(sz))
    print("  A entries          :", sorted({v for r in A for v in r}))
    print("  nonzero / max|c|   : %d of 81 / %d (%d bits)" % (st["nz"], st["mx"], st["bits"]))
    print("  total CSD weight   :", st["csd"])
    print("  runtime multipliers: 0   dividers: 0   non-power-of-two scales: 0")
    print()
    print("=== EMITTED ===")
    for p in (good, bad, tb):
        print("  %-22s %6d B" % (os.path.basename(p), os.path.getsize(p)))
    print()
    print("⚠ LUT/FF/CARRY8/DSP ARE NOT PREDICTED HERE. Synthesis is the measurement.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
