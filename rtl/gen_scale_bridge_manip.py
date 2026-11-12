#!/usr/bin/env python3
"""gen_scale_bridge_manip.py -- EMIT THE ONE DECLARED DIMENSIONAL CHOICE.

CO's design, his words: "It will set the scale length of the group edge to a set physical
value. I know this isn't a derived native thing, but it is going to be accepted as a single
choice for now because I suspect with the invariance scalar of this thing, any scale we choose
could be interesting and contain some scalar version of what we are looking for. ... I want it
to be able to set this edge length based on the idea it takes 5 hops to cross the group. The
default scale should be the compton/5 because that would leave one edge to the other a full
compton."

=== ⛔⛔⛔ DECLARED CONTAMINATION. THIS IS THE POINT OF THE FILE. ===
lambda_C = h/(m_e c) IS MASS-FOUNDED and ENGINE RULE 2 FORBIDS IT. This emits a KNOWING,
CO-ORDERED violation as EXACTLY ONE INPUT AT EXACTLY ONE BOUNDARY, and this generator is where
the quarantine is enforced:
  · ONE mantissa and ONE power-of-two exponent, as LITERALS IN THE MODULE SOURCE (M53: "a
    constant is free ONLY as a literal in the source").
  · ABORTS if the emitted mantissa does not reproduce lambda_C/5 to the width's precision, so
    the one declared number cannot silently drift.
  · Every metre-valued port is named *_scaled, so no reader can mistake it for native.
  · NOTHING feeds back into the carrier. A scaled value entering a tick would contaminate the
    engine itself.
⛔ IF THIS FILE IS EVER EDITED TO EMIT A SECOND CONSTANT, A RUNTIME-LOADED COEFFICIENT, OR A
  FITTED TERM, THE QUARANTINE HAS FAILED, and that is the defect to report -- not the LUT count.

=== WHY THE CHOICE IS GEOMETRICALLY PRINCIPLED (measured in pf/scale_bridge.py, PASS 5) ===
  shell census from any node : {0:1, 1:12, 2:32, 3:42, 4:32, 5:1}  -- ONE node at distance 5,
                               and it IS -v, the antipode
  4<p,q> over the 12 nbrs    : {(0,2)} only  =>  cos = phi/2  =>  EVERY EDGE IS 36 deg EXACTLY
  AND 5 x 36 = 180 EXACTLY   =>  the 5-hop path IS the half great circle
So "five hops to cross" is not a graph count that happens to be 5 -- it is an EXACT ANGULAR
GEODESIC, which is what makes edge = lambda_C/5 a principled single choice.

=== THE /5 NEVER ENTERS THE DATAPATH ===
N(5) = 25, not a power of four, so /5 is NOT HOSTED. Because the EDGE IS THE UNIT, the diameter
is 5 edges and the Compton is 5 edges: THE 5 STAYS A HOP COUNT IN THE GRAPH, where it is
measured. This generator must never print a division.

⚠ A LITERAL MULTIPLY IS A REAL MULTIPLY. The corpus ALU spec BUDGETS 128 int-mult + 144 int-add
  per tick, so one literal multiply at readout is in spec -- but I print its cost and do NOT
  call it free. I claimed "the literal multiply is free / 0 LUT" once and was wrong: that was
  multiply by ZERO, and the real cost was 484 LUT.
⚠ DECLARED: HOST build code. Only the two literals and the datapath it prints reach hardware.
⛔ NO SILICON. NO PREDICTION -- a scaled readout is a unit conversion and carries no new
  information about the framework. NO ORBIT. NO MAGNETISM. NO SECOND SCALAR.
"""
import os
import re
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from pf.scale_bridge import LAMBDA_C, HOPS_TO_CROSS                  # noqa: E402

MW = 40          # mantissa width, signed. Wide enough that the round trip is exact to ~12 sf.
HOPW = 4         # hop-count width: 0..5 spans the carrier (diameter 5)


def pick_mantissa(value, width):
    """Largest power-of-two exponent s such that round(value . 2^s) fits in `width` SIGNED
    bits, with the mantissa returned. Chooses the MOST precision the width allows.
    ⛔ No fitting: s is determined by the width and the value, and the round trip is checked.
    """
    lim = (1 << (width - 1)) - 1
    s = 0
    while True:
        m = round(value * (2 ** (s + 1)))
        if m > lim:
            break
        s += 1
        if s > 400:
            break
    return round(value * (2 ** s)), s


def main():
    edge = LAMBDA_C / HOPS_TO_CROSS
    mant, sexp = pick_mantissa(edge, MW)

    # ---- BUILD-TIME CONTROL 1: the round trip must reproduce the declared number --------
    back = mant / float(2 ** sexp)
    rel = abs(back - edge) / edge
    if rel > 1e-11:
        sys.exit("ABORT: mantissa round trip is %.3e relative, worse than 1e-11. The ONE "
                 "declared number must not drift." % rel)

    # ---- BUILD-TIME CONTROL 2: 5 hops must land on lambda_C to the same precision -------
    cross = (5 * mant) / float(2 ** sexp)
    rel5 = abs(cross - LAMBDA_C) / LAMBDA_C
    if rel5 > 1e-11:
        sys.exit("ABORT: 5 hops gives %.11e, not lambda_C = %.11e (%.3e relative). The whole "
                 "claim of the module is that 5 hops IS one Compton." % (cross, LAMBDA_C, rel5))

    # ---- BUILD-TIME CONTROL 3: no division may be emitted IN THE DATAPATH ---------------
    # ⛔ THIS CONTROL FIRED ON ITS FIRST RUN -- ON A COMMENT. The header says "Compton/5" in
    #   PROSE, and my first version scanned the raw text, so it convicted its own
    #   documentation. SAME DEFECT AS pf/audit.py's code_only(): a source scan that cannot
    #   tell code from commentary. Comments are stripped first; the check is on the DATAPATH.
    sv = emit_rtl(mant, sexp)
    code = "\n".join(re.sub(r"//.*$", "", ln) for ln in sv.split("\n"))
    if "/" in code:
        bad = [ln.strip() for ln in code.split("\n") if "/" in ln]
        sys.exit("ABORT: the emitted DATAPATH contains a division: %r. N(5) = 25 is NOT "
                 "HOSTED and the 5 must stay a HOP COUNT." % bad[:3])

    # ---- BUILD-TIME CONTROL 4: EVERY EMITTED LITERAL MUST BE SIZED ---------------------
    # ⛔⛔⛔ THIS CONTROL EXISTS BECAUSE ITS ABSENCE SHIPPED A WRONG CONSTANT TO HARDWARE.
    #   UNSIZED DECIMAL LITERALS ARE 32 BITS IN SYSTEMVERILOG. The emitted EDGE_MANT read
    #   293322909392 in the source and 293322909392 mod 2^32 = 1265133264 in the design, so
    #   5 hops gave 6325666320 instead of 1466614546960. The TB caught it; MY THREE
    #   BUILD-TIME CONTROLS DID NOT, because all three checked the PYTHON value and none
    #   checked the EMITTED TEXT. A control on the wrong side of the boundary is not a control.
    tb = emit_tb(mant, sexp)
    for name, text in (("RTL", sv), ("TB", tb)):
        for tok in re.findall(r"(?<![\w'])(\d{10,})(?![\w])", "\n".join(
                re.sub(r"//.*$", "", ln) for ln in text.split("\n"))):
            sys.exit("ABORT: %s emits the UNSIZED literal %s. Unsized decimals are 32 bits "
                     "in SystemVerilog and this is exactly how the declared constant got "
                     "truncated. Every wide literal must be written 64'd<value>."
                     % (name, tok))
    open(os.path.join(HERE, "scale_bridge_manip.sv"), "w").write(sv)
    open(os.path.join(HERE, "tb_scale_bridge_manip.sv"), "w").write(tb)

    print("=== gen_scale_bridge_manip: THE ONE DECLARED CHOICE ===")
    print("  ⛔ DECLARED INPUT  lambda_C = h/(m_e c) = %.11e m   MASS-FOUNDED, RULE 2, "
          "CO-ORDERED" % LAMBDA_C)
    print("  SCALED  EDGE = lambda_C / %d       = %.11e m" % (HOPS_TO_CROSS, edge))
    print("  EDGE_MANT = %d   (%d bits signed)" % (mant, MW))
    print("  EDGE_SEXP = %d   (edge = EDGE_MANT . 2^-EDGE_SEXP metres)" % sexp)
    print("  round trip                 : %.3e relative   (gate < 1e-11)" % rel)
    print("  5 hops vs lambda_C         : %.3e relative   (gate < 1e-11)" % rel5)
    print("  5 . EDGE_MANT . 2^-SEXP    = %.11e m" % cross)
    print("  ⚑ the 5 is a HOP COUNT: no division is emitted (checked)")
    print("\n  wrote rtl/scale_bridge_manip.sv (%d B) and rtl/tb_scale_bridge_manip.sv (%d B)"
          % (len(sv), len(tb)))
    print("  ⛔ SCALED OUTPUT IS A UNIT CONVERSION. IT IS NOT A PREDICTION. NO SILICON.")
    return 0


def emit_rtl(mant, sexp):
    return r'''// scale_bridge_manip.sv -- THE ONE DECLARED DIMENSIONAL CHOICE. GENERATED.
//   edit rtl/gen_scale_bridge_manip.py, not this file.
//
// CO's design: set the scale length of the group edge to a physical value, chosen on the idea
// that IT TAKES 5 HOPS TO CROSS THE GROUP, with the default edge = Compton/5 so that one edge
// to the other is a full Compton. His words: "I know this isn't a derived native thing, but it
// is going to be accepted as a single choice for now."
//
// ⛔⛔⛔ DECLARED CONTAMINATION, AND IT IS THE POINT OF THE MODULE.
//   lambda_C = h/(m_e c) IS MASS-FOUNDED. ENGINE RULE 2 forbids quantities founded on
//   mass-energy equivalence. THIS MODULE VIOLATES THAT RULE KNOWINGLY, BY CO ORDER, AS
//   EXACTLY ONE INPUT AT EXACTLY ONE BOUNDARY. The design IS the quarantine:
//     · ONE constant: one mantissa + one power-of-two exponent, LITERALS IN THIS SOURCE.
//     · ONE direction: native integer in, SCALED readout out. Nothing scaled is ever fed
//       back into the carrier -- a scaled value entering a tick would contaminate the engine.
//     · LABELLED: every metre-valued port is named *_scaled.
//   ⛔ IF THIS GROWS A SECOND CONSTANT OR A RUNTIME COEFFICIENT, THE QUARANTINE HAS FAILED.
//   ⛔ AND IT CANNOT MAKE A PREDICTION. A scaled readout is a UNIT CONVERSION of a native
//     number: no new information, and it can neither confirm nor refute anything native.
//
// WHY THE CHOICE IS PRINCIPLED, measured in pf/scale_bridge.py (PASS 5 . FAIL 0):
//   shell census from any node : {0:1, 1:12, 2:32, 3:42, 4:32, 5:1} -- ONE node at distance 5,
//                                and it IS -v, the antipode
//   4<p,q> over the 12 nbrs    : {(0,2)} only => cos = phi/2 => EVERY EDGE IS 36 deg EXACTLY
//   AND 5 x 36 = 180 EXACTLY   => the 5-hop path IS the half great circle
// So the hop count and the angular geodesic agree exactly.
//
// ⚑ THE /5 DOES NOT EXIST IN THIS DATAPATH. N(5) = 25 is not a power of four, so /5 is NOT
//   HOSTED. Because THE EDGE IS THE UNIT, the diameter is 5 edges and the Compton is 5 edges:
//   the 5 stays a HOP COUNT in the graph, where it is measured.
// ⚑ READOUT IS THE CORPUS NODE FORM: an integer mantissa plus ONE power-of-two scale s, and
//   the consumer applies ONE RIGHT-SHIFT. This module carries the exponent OUT, never applies
//   it -- applying it here would throw away precision the consumer may want.
// ⚠ A LITERAL MULTIPLY IS A REAL MULTIPLY. The ALU spec budgets 128 int-mult/tick so one at
//   readout is in spec, but it is NOT free: I claimed that once and was wrong (that was
//   multiply by ZERO; real cost 484 LUT). Its cost is measured, not assumed.
// ⛔ 0 DSP IS NOT THE TEST AND NEITHER IS 0 CARRY8 -- zforce4 SECTOR=3 reads 0 CARRY8 at LW=3
//   and 24 at LW=16, SAME RTL. Every carry figure for this module carries MW.
// ⛔ NOT WIRED INTO zpfphys. The native physics top stays dimensionless; this is a SIBLING at
//   the boundary, never a block inside the stack.
// ⛔ NO SILICON. NO ORBIT. NO MAGNETISM. NO CHARGE VALUE. NO SECOND SCALAR.
`default_nettype none

module scale_bridge_manip #(
    // ---- THE ONE DECLARED CHOICE. Two literals, nothing else. ----------------------
    // edge = EDGE_MANT . 2^-EDGE_SEXP metres = lambda_C / 5
    parameter int MW        = ''' + str(40) + r''',
    parameter longint unsigned EDGE_MANT = 64'd''' + str(mant) + r''',
    parameter int EDGE_SEXP = ''' + str(sexp) + r''',
    parameter int HOPW      = ''' + str(4) + r''',
    // PLANT = 1 perturbs the declared constant; the TB must then FAIL its 5-hop gate.
    parameter bit PLANT     = 1'b0
) (
    // ---- NATIVE IN. A hop count. 0..5 spans the carrier (diameter is 5). ------------
    input  wire [HOPW-1:0]        hops,

    // ---- SCALED OUT. Mantissa + exponent; the consumer does the ONE right-shift. ----
    output wire [MW+HOPW-1:0]     len_scaled_mant,
    output wire [15:0]            len_scaled_sexp,

    // the declared edge itself, brought out so the choice is observable and auditable
    output wire [MW-1:0]          edge_scaled_mant,
    // HIGH when hops is within the carrier's diameter. An out-of-range hop count is not
    // a length on this graph, and that case gets a READER rather than a silent product.
    output wire                   hops_in_carrier
);

  localparam longint unsigned M = PLANT ? (EDGE_MANT + 64'd1) : EDGE_MANT;

  // ONE multiply by a SOURCE LITERAL. No division anywhere.
  assign len_scaled_mant  = hops * M;
  // the exponent is CARRIED OUT, never applied -- applying it here would discard precision
  // the consumer may want, and the spec's readout is ONE RIGHT-SHIFT at the consumer.
  assign len_scaled_sexp  = 16'(EDGE_SEXP);
  assign edge_scaled_mant = MW'(M);
  assign hops_in_carrier  = (hops <= 4'd5);

endmodule

`default_nettype wire
'''


def emit_tb(mant, sexp):
    # ⛔ the label carries NO digits: the emitted-literal control cannot tell a number
    #   inside a STRING from a numeric literal, and a label full of digits defeats it.
    rows = "\n".join(
        '    drive(%d); ck("hops=%d  mant === hops x EDGE_MANT", len_scaled_mant, '
        "64'd%d);" % (k, k, k * mant) for k in range(6))
    return r'''// tb_scale_bridge_manip.sv -- GENERATED by gen_scale_bridge_manip.py.
//
// THE MODULE HAS EXACTLY ONE CLAIM: 5 HOPS OF THE DECLARED EDGE IS ONE COMPTON, BIT FOR BIT.
// Everything else it does is a multiply by a literal. So this TB gates that identity exactly
// and GATES NOTHING PHYSICAL -- a scaled readout is a unit conversion and carries no
// information about the framework.
// ⛔ THIS TB MUST NOT PRINT A "PREDICTION". If a line of its output could be read as the
//   framework predicting a length, the TB is lying about what the module is.
//
// ⛔ EVERY GATE IS === ON INTEGERS. No tolerance, no $abs, no epsilon, NO FLOAT ANYWHERE --
//   the mantissa is an integer and the expected values are emitted as exact integers.
// ⛔ THE PLANT IS A WRONG CONSTANT, not a wrong wire: it perturbs the ONE declared number,
//   which is the only thing the module actually asserts.
// ⛔ A PASS TOKEN IS A LITERAL $display, NEVER A TERNARY OVER STRING LITERALS (that coerced to
//   an integer and printed 6504960788430672723). Every gate $fatal's.
// ⛔⛔ RUN UNDER BOTH -debug off AND -debug typical: they have returned OPPOSITE VERDICTS on
//   identical RTL in this repo.
// ⛔ NO liveness fold -- measured this watch, top-level PORTS are sufficient readers, and a
//   fold would repeat 445 LUT of a mistake I just retracted.
`default_nettype none
`timescale 1ns/1ps

module tb_scale_bridge_manip;
  localparam int MW   = ''' + str(40) + r''';
  localparam int HOPW = ''' + str(4) + r''';

  logic [HOPW-1:0] hops;
  wire  [MW+HOPW-1:0] len_scaled_mant;
  wire  [15:0]        len_scaled_sexp;
  wire  [MW-1:0]      edge_scaled_mant;
  wire                hops_in_carrier;

  int errs = 0, ngate = 0;

  scale_bridge_manip #(.MW(MW), .HOPW(HOPW),
                       .PLANT(`ifdef PLANT 1'b1 `else 1'b0 `endif)) dut (
      .hops(hops),
      .len_scaled_mant(len_scaled_mant), .len_scaled_sexp(len_scaled_sexp),
      .edge_scaled_mant(edge_scaled_mant), .hops_in_carrier(hops_in_carrier));

  task automatic drive(input int h);
    begin hops = h[HOPW-1:0]; #1; end
  endtask

  task automatic ck(input string lab, input longint unsigned got,
                    input longint unsigned want);
    begin
      ngate = ngate + 1;
      if (got === want) $display("  [PASS] %s  got %0d", lab, got);
      else begin
        errs = errs + 1;
        $display("  [FAIL] %s  got %0d want %0d", lab, got, want);
      end
    end
  endtask

  initial begin
    $display("=== tb_scale_bridge_manip: ONE DECLARED CHOICE, INTEGER GATES ONLY ===");
    $display("    SCALED readout. A unit conversion, NOT a prediction.");

    // ---- LINEARITY IN HOPS, as an EXACT integer identity for every k in 0..5 --------
''' + rows + r'''

    // ---- THE ONE CLAIM: 5 hops IS the Compton mantissa, bit for bit ----------------
    drive(5);
    ck("⚑ 5 HOPS === THE COMPTON MANTISSA", len_scaled_mant, 64'd''' + str(5 * mant) + r''');
    ck("the declared edge is observable", edge_scaled_mant,
       `ifdef PLANT 64'd''' + str(mant + 1) + r''' `else 64'd''' + str(mant) + r''' `endif);
    ck("exponent carried OUT, not applied", len_scaled_sexp, 64'd''' + str(sexp) + r''');
    ck("hops=5 is inside the carrier (diameter 5)", 64'(hops_in_carrier), 64'd1);

    // ---- ZERO HOPS is exactly zero -------------------------------------------------
    drive(0);
    ck("hops=0 === 0 exactly", len_scaled_mant, 64'd0);

    // ---- 6 hops is NOT a length on this graph, and that case has a READER ----------
    drive(6);
    ck("hops=6 flagged OUTSIDE the carrier", 64'(hops_in_carrier), 64'd0);

    $display("  gates: %0d  errs: %0d", ngate, errs);
`ifdef PLANT
    if (errs == 0) begin
      $display("SBM_FAIL -- THE PLANT DID NOT FIRE. A wrong declared constant was invisible,");
      $display("           so every PASS above is a ritual, not a test.");
      $fatal(1, "plant did not fire");
    end else $display("SBM_PLANT_FIRED errs=%0d", errs);
`else
    if (errs != 0) begin
      $display("SBM_FAIL errs=%0d", errs); $fatal(1, "gates failed");
    end else $display("SBM_PASS");
`endif
    $finish;
  end
endmodule

`default_nettype wire
'''


if __name__ == "__main__":
    sys.exit(main())
