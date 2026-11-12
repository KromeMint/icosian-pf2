#!/usr/bin/env python3
"""gen_zhosted4.py -- EMIT THE HOSTED SECTOR OF THE RESOLVENT. zresolv9, REDONE.

CO this watch: "this zresolv9 bs needs to be redone because those lut and carry numbers tell
a story."

=== THE STORY, MEASURED FRESH THIS WATCH (OOC, xck26-sfvc784-2LV-c, -max_dsp 0) ===
    zresolv9        15,807 LUT   2,523 CARRY8     all NINE retentions, one matvec
    zcolour  LW=8      286 LUT      25 CARRY8
    zforce4  S3/4/5/6   28/9/24/28    0 CARRY8    all four sectors
    zforce_class        12 LUT        0 CARRY8
    zeweak               6 LUT        0 CARRY8
EVERY FORCE IS CARRY-FREE. THE RESOLVENT IS THE ONLY MODULE BLEEDING CARRIES.

And pf/scale.py (PASS 12) names the culprit without ambiguity. Of the nine retentions
tau_d = 1/(1 - mu_d), EXACTLY FOUR are HOSTED -- expressible as +-phi^n . 2^k, which is
decided by N(+-phi^n . 2^k) = +-4^k and nothing else -- and FIVE ARE NOT:

    tau(mu=1)         = conserved register (Pi restores it; tau_1 := 1)   HOSTED
    tau(mu=phi/2)     = +phi^2  . 2^1    irrep 2                          HOSTED
    tau(mu=(1-phi)/2) = +phi^-2 . 2^1    irrep 2'                         HOSTED
    tau(mu=0)         = +phi^0  . 2^0    irrep 5, F15's transparent kernel HOSTED
    tau(phi/3) (6/5,3/5) · tau((1-phi)/3) (9/5,-3/5) · 4/3 · 4/5 · 6/7    NOT HOSTED

and odd(12600) = 3 . 5 . 7 is a CENSUS of those five -- the same multiset, multiplicity for
multiplicity, derived with no reference to 12600, while the hosted four contribute NO odd
prime at all.
⇒⇒ zresolv9 DID NOT HAVE A LUT PROBLEM. It had FIVE MODES whose scale the carrier has no
  unit for, and it paid 2,523 carry chains for them. THIS MODULE IS THE OTHER HALF.

=== THE DATAPATH IS THE CARRIER'S OWN TWO LANE OPERATIONS, AND NOTHING ELSE ===
    x phi    : (a,b) -> (b, a+b)         ONE ADD
    x phi^-1 : (a,b) -> (b-a, a)         ONE SUBTRACT        (phi^-1 = phi - 1)
    x 2      : s -> s + 1                AN EXPONENT INCREMENT, not a mantissa shift
composed twice:
    x phi^2  : (a,b) -> (a+b, a+2b)      TWO ADDS            tau_2  = 2.phi^2
    x phi^-2 : (a,b) -> (2a-b, b-a)      TWO SUBTRACTS       tau_2' = 2.phi^-2
and irreps 1 and 5 are WIRES (tau = 1 exactly).
⇒ NO multiply, NO divider, NO reciprocal, NO rounding, NO Q-format mantissa, NO DSP, and NO
  non-power-of-two literal. The scale is the exponent s, cleared by ONE RIGHT-SHIFT at
  readout -- the corpus ALU node form.

=== R40 C5 IS THE REASON THIS SECTOR EXISTS, AND IT IS NOT MY IDENTITY ===
N(tau) = tau . sigma(tau) = tau . tau^gal, and R40 C5 states that product in closed form:
    tau_d . tau_d^gal = d^2 / (d^2 - d - 1)
which is a power of four at d=1 (-1 = 4^0) and d=2 (4 = 4^1) AND NOWHERE ELSE: 9/5, 16/11,
25/19, 36/29. R40 C1: the gap eigenvalue phi/2 is owned by SPINOR-2 ALONE. R40 C2:
kappa . tau_2 IS G_nat.
⇒ THE COUPLING RIDES ON THE ONE MODE WHOSE RETENTION THE CARRIER CAN HOST.

⚠⚠ THIS IS A PARTIAL OPERATOR AND EVERY OUTPUT SAYS SO. It is NOT a cheaper
  (I - Pbar + Pi)^-1 and cannot be: the unhosted five are REAL EIGENVALUES of the carrier's
  own transport, and dropping them changes the operator. If this comes out carry-free the
  honest headline is "the hosted four cost X", NEVER "the resolvent now costs X".
⚠ AND (I - (phi/2)R) is NOT (I - Pbar + Pi). Unreconciled. Not reconciled here.
=== MEASURED, THIS WATCH, OOC xck26-sfvc784-2LV-c -max_dsp 0 ===
    zhosted4  LW=3    21 LUT     0 CARRY8
    zhosted4  LW=4    30 LUT     0 CARRY8
    zhosted4  LW=6    42 LUT     1 CARRY8
    zhosted4  LW=8    52 LUT     4 CARRY8
    zhosted4  LW=16   74 LUT    11 CARRY8
    zhosted4  LW=44  186 LUT    24 CARRY8     <- zresolv9's OWN word width
    zresolv9  LW=44  15,807 LUT 2,523 CARRY8
⇒ AT EQUAL 44-BIT WIDTH: 85x fewer LUT and 105x fewer carry chains. Width-matched, so the
  ratio is real and not a units trick.
xsim: 42 gates, errs 0, ZH4_PASS under BOTH -debug off AND -debug typical; the planted lane
swap FIRES with 18 errors in both modes.

=== ⛔⛔⛔ AND THE SAME RUN REFUTED A CLAIM I HAVE MADE REPEATEDLY ===
    zforce4 SECTOR=3  LW=3    0 CARRY8      <- the figure in host/four_forces.py's table
    zforce4 SECTOR=3  LW=8    0 CARRY8
    zforce4 SECTOR=3  LW=16  24 CARRY8      <- SAME RTL, SAME SECTOR, ONLY THE WIDTH MOVED
⇒⇒ "0 CARRY8" IN THE FORCE TABLE IS A LIMB-WIDTH EFFECT, NOT A NATIVITY CERTIFICATE. The
  forces read zero because they run at LW=3, not because they are more native than the
  resolvent. CO's standing rule "0 DSP IS NOT A NATIVITY TEST" applies one level up:
  **0 CARRY8 IS NOT A NATIVITY TEST EITHER.**
⇒ A binary integer add HAS a carry chain. Hosting removes the ODD PRIMES from the scale; it
  does not and cannot remove the carry logic of addition. What hosting actually buys is
  measured above: 105x at matched width. That is the honest claim, and it is smaller and
  more specific than "carry-free".
⚠ SO EVERY CARRY8 FIGURE MUST CARRY ITS LIMB WIDTH. A bare "0 CARRY8" is not a result.

⚠ DECLARED: HOST build code. Only the lane wiring and the exponent deltas reach hardware.
⛔ NO SILICON. Emits RTL + TB. OOC synthesis for cost, xsim for correctness.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from pf.exact import Q5                                              # noqa: E402
from pf.field import Carrier9                                        # noqa: E402
from pf.scale import PHI, ONE, hosted, norm                          # noqa: E402

# ---------------------------------------------------------------------------------------
# 1. THE FOUR MODES, AND THE REJECTED FIFTH. Nothing below is typed as a value: each mu is
#    built from integers and phi, re-verified as an exact root of the carrier's OWN
#    charpoly, and then its retention is put through the hosting predicate.
#    ⛔ M156's defect was verifying a FORMULA AGAINST ITSELF. So the charpoly check is not
#      optional and the generator ABORTS on it.
# ---------------------------------------------------------------------------------------
MODES = [
    ("1",  "irrep 1  conserved register (Pi restores it)", ONE),
    ("2",  "irrep 2  the gap mode, owns phi/2 (R40 C1)",   PHI / Q5(2, 0)),
    ("2p", "irrep 2' the Galois partner of the gap mode",  (ONE - PHI) / Q5(2, 0)),
    ("5",  "irrep 5  F15's transparent kernel",            Q5(0, 0)),
]
REJECT = ("phi/3", PHI / Q5(3, 0))          # must be REJECTED by the same predicate


def derive():
    """Return {tag: (sign, n, k)} for the four hosted retentions, or abort."""
    C = Carrier9()
    out = {}
    for tag, why, mu in MODES:
        if not C.eval_charpoly(mu).is_zero():
            sys.exit("ABORT: mu for %s is not a root of the carrier's charpoly" % tag)
        tau = Carrier9.retention(mu)
        if tau is None:                      # mu = 1; the resolvent convention is tau := 1
            tau = ONE
        h = hosted(tau)
        if h is None:
            sys.exit("ABORT: tau(%s) = %s is NOT HOSTED -- N = %s. The module's whole claim "
                     "is that these four are +-phi^n.2^k." % (tag, tau, norm(tau)))
        out[tag] = (h, tau, why)

    # ⛔ THE NEGATIVE CONTROL IS PART OF THE BUILD, not a separate script. If the predicate
    #   accepts the fifth mode it is accepting everything, and the four above mean nothing.
    rtau = Carrier9.retention(REJECT[1])
    if hosted(rtau) is not None:
        sys.exit("ABORT: the predicate accepted tau(%s) = %s, which is EXACT but NOT "
                 "HOSTED. A test that accepts everything has measured nothing."
                 % (REJECT[0], rtau))

    # ⚑ R40 C5 at d=2, in integers. tau_2 . tau_2' must be EXACTLY 4.
    prod = out["2"][1] * out["2p"][1]
    if not (prod - Q5(4, 0)).is_zero():
        sys.exit("ABORT: tau_2 . tau_2' = %s, not 4. R40 C5 at d=2 gives "
                 "d^2/(d^2-d-1) = 4, and that identity is WHY this sector is hosted." % prod)
    return out


# ---------------------------------------------------------------------------------------
# 2. THE EXACT LANE OPERATIONS, in Python, so the TB's expectations come from the same
#    place the RTL does.
#    ⛔ NAME MUST NOT STAND FOR PLACE: there is no TAU[d] table anywhere. The add-lane IS
#      irrep 2 and the subtract-lane IS irrep 2'. The structure is the label.
# ---------------------------------------------------------------------------------------
def lane_phi2(a, b):
    """x phi^2 : (a,b) -> (a+b, a+2b). TWO ADDS."""
    t = a + b
    return (t, t + b)


def lane_phi_m2(a, b):
    """x phi^-2 : (a,b) -> (2a-b, b-a). TWO SUBTRACTS."""
    u = b - a
    return (a - u, u)


def check_lanes():
    """The lanes must REPRODUCE the retentions they claim, as Z[phi] elements, and must be
    mutual inverses. Measured on a spread of limb pairs, not asserted."""
    vecs = [(1, 0), (0, 1), (1, 1), (2, -1), (-3, 2), (5, 3), (-7, -4), (12, -5)]
    # the unit input must give phi^2 and phi^-2 exactly
    if lane_phi2(1, 0) != (1, 1):
        sys.exit("ABORT: x phi^2 on 1 gave %s, not (1,1) = phi^2" % (lane_phi2(1, 0),))
    if lane_phi_m2(1, 0) != (2, -1):
        sys.exit("ABORT: x phi^-2 on 1 gave %s, not (2,-1) = phi^-2" % (lane_phi_m2(1, 0),))
    # and the two lanes must invert each other on every vector
    for a, b in vecs:
        p = lane_phi2(a, b)
        if lane_phi_m2(*p) != (a, b):
            sys.exit("ABORT: lanes are not mutual inverses on (%d,%d)" % (a, b))
    # ⛔ AND THE PLANT MUST BE DETECTABLE: swapping the lanes must CHANGE the answer, or the
    #   TB's planted fault cannot fire and the whole suite is a ritual.
    same = [v for v in vecs if lane_phi2(*v) == lane_phi_m2(*v)]
    if same:
        sys.exit("ABORT: lanes agree on %s, so a lane swap would be invisible there" % same)
    return vecs


def main():
    info = derive()
    vecs = check_lanes()

    print("=== gen_zhosted4: THE FOUR HOSTED RETENTIONS, DERIVED ===")
    for tag, _, _ in MODES:
        (sg, n, k), tau, why = info[tag]
        print("  tau_%-3s = %sphi^%-2d . 2^%-2d  = %-14s N = %-8s  %s"
              % (tag, "-" if sg < 0 else "+", n, k, tau, norm(tau), why))
    print("  REJECTED control: tau(%s) = %s  N = %s  -- NOT HOSTED, as required"
          % (REJECT[0], Carrier9.retention(REJECT[1]),
             norm(Carrier9.retention(REJECT[1]))))
    print("  R40 C5 at d=2: tau_2 . tau_2' = 4 EXACTLY -- the reason this sector is hosted")

    sv = emit_rtl()
    tb = emit_tb(vecs)
    open(os.path.join(HERE, "zhosted4.sv"), "w").write(sv)
    open(os.path.join(HERE, "tb_zhosted4.sv"), "w").write(tb)
    print("\n  wrote rtl/zhosted4.sv (%d bytes) and rtl/tb_zhosted4.sv (%d bytes)"
          % (len(sv), len(tb)))
    print("  ⚠ PARTIAL OPERATOR: the HOSTED FOUR, not the resolvent. NO SILICON.")
    return 0


def emit_rtl():
    return r'''// zhosted4.sv -- THE HOSTED SECTOR OF F11's RESOLVENT. GENERATED by gen_zhosted4.py.
//
// zresolv9 applied all NINE retentions in one matvec and measured 15,807 LUT / 2,523 CARRY8.
// pf/scale.py shows WHY: five of the nine retentions are NOT HOSTED -- not expressible as
// +-phi^n . 2^k -- and odd(12600) = 3.5.7 is a census of exactly those five. This module is
// the other four, built as what they are.
//
//   tau_1  = 1 exactly            conserved register (Pi restores it)   A WIRE
//   tau_2  = +phi^2  . 2^1        x phi^2  = (a,b)->(a+b, a+2b)   TWO ADDS      + exponent
//   tau_2p = +phi^-2 . 2^1        x phi^-2 = (a,b)->(2a-b, b-a)   TWO SUBTRACTS + exponent
//   tau_5  = 1 exactly            F15's transparent kernel              A WIRE
//
// NO multiply, NO divider, NO reciprocal, NO rounding mode, NO Q-format mantissa, NO DSP,
// NO non-power-of-two literal. The x2 is an EXPONENT INCREMENT, never a mantissa shift, so
// NOTHING TRUNCATES.
//
// R40 C5 at d=2: tau_2 . tau_2' = d^2/(d^2-d-1) = 4 EXACTLY. That identity -- a pure power
// of two -- IS why this sector is hosted, and R40 C1 puts the gap mode phi/2 on irrep 2
// alone while R40 C2 makes kappa.tau_2 the coupling G_nat. The coupling rides the one mode
// whose retention the carrier can host.
//
// ⚠⚠ PARTIAL OPERATOR. This is NOT (I - Pbar + Pi)^-1 and cannot be: the unhosted five are
//   REAL eigenvalues of the carrier's transport. Report "the hosted four", never "the
//   resolvent".
// ⛔ PLANT = 1 swaps the two lane operations. Both lanes are legal hosted carrier elements,
//   so the plant tests WHICH LANE IS WHICH IRREP -- the claim -- and not a typo.
// ⛔ NO SILICON.
`default_nettype none

module zhosted4 #(
    parameter int LW    = 8,          // signed limb width in
    parameter int OW    = LW + 3,     // signed limb width out; x phi^2 grows by <= 2 bits
    parameter int SW    = 5,          // exponent width
    parameter bit PLANT = 1'b0        // 1 = swap the lanes; the TB must then FAIL
) (
    input  wire signed [LW-1:0] a1,  b1,      // irrep 1   tau = 1
    input  wire signed [LW-1:0] a2,  b2,      // irrep 2   tau = 2.phi^2
    input  wire signed [LW-1:0] a2p, b2p,     // irrep 2'  tau = 2.phi^-2
    input  wire signed [LW-1:0] a5,  b5,      // irrep 5   tau = 1 (transparent)
    input  wire        [SW-1:0] s_in,         // shared power-of-two scale
    output wire signed [OW-1:0] o1a,  o1b,
    output wire signed [OW-1:0] o2a,  o2b,
    output wire signed [OW-1:0] o2pa, o2pb,
    output wire signed [OW-1:0] o5a,  o5b,
    output wire        [SW-1:0] s1, s2, s2p, s5
);

  // ---- the two lane operations. This is the entire datapath. --------------------------
  // x phi^2 : (a,b) -> (a+b, a+2b). TWO ADDS, and a+2b reuses (a+b), so the second add is
  // (a+b)+b and no multiply by 2 appears anywhere.
  wire signed [OW-1:0] p_t   = $signed(a2)  + $signed(b2);
  wire signed [OW-1:0] p_a   = p_t;
  wire signed [OW-1:0] p_b   = p_t + $signed(b2);

  // x phi^-2 : (a,b) -> (2a-b, b-a). TWO SUBTRACTS, and 2a-b reuses (b-a) as a-(b-a).
  wire signed [OW-1:0] m_u   = $signed(b2p) - $signed(a2p);
  wire signed [OW-1:0] m_b   = m_u;
  wire signed [OW-1:0] m_a   = $signed(a2p) - m_u;

  // ---- the lanes carry their irrep STRUCTURALLY. No index, no TAU[] table. ------------
  assign o2a  = PLANT ? m_a : p_a;
  assign o2b  = PLANT ? m_b : p_b;
  assign o2pa = PLANT ? p_a : m_a;
  assign o2pb = PLANT ? p_b : m_b;

  // the x2 of tau = 2.phi^(+-2) is an EXPONENT INCREMENT. The mantissa is untouched.
  assign s2   = s_in + 1'b1;
  assign s2p  = s_in + 1'b1;

  // ---- tau = 1 EXACTLY on irreps 1 and 5. Wires, and they must stay readable. ---------
  assign o1a  = $signed(a1);
  assign o1b  = $signed(b1);
  assign o5a  = $signed(a5);
  assign o5b  = $signed(b5);
  assign s1   = s_in;
  assign s5   = s_in;

endmodule

`default_nettype wire
'''


def emit_tb(vecs):
    rows = []
    for a, b in vecs:
        pa, pb = lane_phi2(a, b)
        ma, mb = lane_phi_m2(a, b)
        rows.append((a, b, pa, pb, ma, mb))

    body = []
    for a, b, pa, pb, ma, mb in rows:
        body.append(
            "    drive(%d, %d);\n"
            "    ck2(\"x phi^2  on (%d,%d)\",  o2a,  o2b,  %d, %d);\n"
            "    ck2(\"x phi^-2 on (%d,%d)\",  o2pa, o2pb, %d, %d);\n"
            "    ck2(\"tau=1 wire irrep1\",    o1a,  o1b,  %d, %d);\n"
            "    ck2(\"tau=1 wire irrep5\",    o5a,  o5b,  %d, %d);\n"
            % (a, b, a, b, pa, pb, a, b, ma, mb, a, b, a, b))

    return r'''// tb_zhosted4.sv -- GENERATED by gen_zhosted4.py.
//
// EVERY GATE IS `===` AGAINST AN EXACT INTEGER LIMB PAIR. No tolerance, no epsilon, no
// $abs, and NO reconstruction of a + b.phi as a float -- that last one is the
// "'proj bits 16' while projecting IN FLOAT" defect, a column that was a lie.
//
// ⛔ A PASS TOKEN IS A LITERAL $display, NEVER A TERNARY OVER STRING LITERALS. That coerced
//   to an integer and printed 6504960788430672723, so the token a harness greps for did not
//   exist. Explicit if/else, two separate $display calls.
// ⛔ EVERY GATE $fatal's. I have shipped ck(label, True) -- a gate that could not fail.
// ⛔⛔ RUN UNDER BOTH -debug off AND -debug typical. They have returned OPPOSITE VERDICTS on
//   identical RTL in this repo (fold=0 ZNT_FAIL vs fold=2 ZNT_PASS) because a signal with no
//   reader is pruned and reads constant 0. Both must print the same token or the run is void.
// ⛔ EXACT COUNTS ON STRUCTURE, ===, NEVER INEQUALITIES.
`default_nettype none
`timescale 1ns/1ps

module tb_zhosted4;
  localparam int LW = 8;
  localparam int OW = LW + 3;
  localparam int SW = 5;

  logic signed [LW-1:0] a1, b1, a2, b2, a2p, b2p, a5, b5;
  logic        [SW-1:0] s_in;
  wire  signed [OW-1:0] o1a, o1b, o2a, o2b, o2pa, o2pb, o5a, o5b;
  wire         [SW-1:0] s1, s2, s2p, s5;

  int errs = 0;
  int ngate = 0;

  zhosted4 #(.LW(LW), .OW(OW), .SW(SW), .PLANT(`ifdef PLANT 1'b1 `else 1'b0 `endif)) dut (
      .a1(a1), .b1(b1), .a2(a2), .b2(b2), .a2p(a2p), .b2p(b2p), .a5(a5), .b5(b5),
      .s_in(s_in),
      .o1a(o1a), .o1b(o1b), .o2a(o2a), .o2b(o2b),
      .o2pa(o2pa), .o2pb(o2pb), .o5a(o5a), .o5b(o5b),
      .s1(s1), .s2(s2), .s2p(s2p), .s5(s5));

  task automatic drive(input int a, input int b);
    begin
      a1  = a; b1  = b;
      a2  = a; b2  = b;
      a2p = a; b2p = b;
      a5  = a; b5  = b;
      s_in = 5'd3;
      #1;
    end
  endtask

  // ck2 compares an INTEGER LIMB PAIR. No tolerance exists in this file.
  task automatic ck2(input string lab, input signed [OW-1:0] ga, gb,
                     input int ea, input int eb);
    begin
      ngate = ngate + 1;
      if (ga === $signed(ea) && gb === $signed(eb)) begin
        $display("  [PASS] %s  got (%0d,%0d)", lab, ga, gb);
      end else begin
        errs = errs + 1;
        $display("  [FAIL] %s  got (%0d,%0d) want (%0d,%0d)", lab, ga, gb, ea, eb);
      end
    end
  endtask

  task automatic ck1(input string lab, input int got, input int want);
    begin
      ngate = ngate + 1;
      if (got === want) begin
        $display("  [PASS] %s  got %0d", lab, got);
      end else begin
        errs = errs + 1;
        $display("  [FAIL] %s  got %0d want %0d", lab, got, want);
      end
    end
  endtask

  initial begin
    $display("=== tb_zhosted4: THE HOSTED FOUR, EXACT INTEGER GATES ===");

''' + "".join(body) + r'''
    // ---- the exponent IS the x2 of tau = 2.phi^(+-2), and tau=1 must not move it ------
    drive(1, 0);
    ck1("exponent: irrep 2  s_in+1",  int'(s2),  4);
    ck1("exponent: irrep 2' s_in+1",  int'(s2p), 4);
    ck1("exponent: irrep 1  UNCHANGED (tau = 1)", int'(s1), 3);
    ck1("exponent: irrep 5  UNCHANGED (tau = 1)", int'(s5), 3);

    // ---- ZERO SOURCE stays identically zero, exponent still advances by the tau --------
    drive(0, 0);
    ck2("zero source irrep 2",  o2a,  o2b,  0, 0);
    ck2("zero source irrep 2'", o2pa, o2pb, 0, 0);
    ck2("zero source irrep 1",  o1a,  o1b,  0, 0);
    ck2("zero source irrep 5",  o5a,  o5b,  0, 0);

    // ---- LANE IDENTITY: x phi^2 then x phi^-2 is the IDENTITY. Fed by hand so the
    //      composition is exercised, not just each lane separately. --------------------
    //      x phi^2 on (3,2) = (5,7); x phi^-2 on (5,7) must return (3,2).
    drive(3, 2);
    ck2("x phi^2 on (3,2)", o2a, o2b, 5, 7);
    a2p = 5; b2p = 7; #1;
    ck2("x phi^-2 on (5,7) RETURNS (3,2) -- mutual inverses", o2pa, o2pb, 3, 2);

    $display("  gates: %0d  errs: %0d", ngate, errs);
`ifdef PLANT
    if (errs == 0) begin
      $display("ZH4_FAIL -- THE PLANT DID NOT FIRE. A lane swap was invisible, so every");
      $display("           PASS above is a ritual, not a test.");
      $fatal(1, "plant did not fire");
    end else begin
      $display("ZH4_PLANT_FIRED errs=%0d -- the lane swap IS detectable", errs);
    end
`else
    if (errs != 0) begin
      $display("ZH4_FAIL errs=%0d", errs);
      $fatal(1, "gates failed");
    end else begin
      $display("ZH4_PASS");
    end
`endif
    $finish;
  end
endmodule

`default_nettype wire
'''


if __name__ == "__main__":
    sys.exit(main())
