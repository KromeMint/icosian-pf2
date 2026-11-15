// ztop.sv -- THE FORCE TOP IN FABRIC. J = A^2 + B^2 + C^2 - A.B.C = 2 + tr([x,y]).
//
// CO 131210Z: "there shouldnt be a force table, there should be force tops..."
// CO 150930Z: "if posture is 'build' lets see you build :) Fire up, Hailo!"
//
// THE OBJECT, from Jip's FTH-01 / N-06, gated in pf/forcetop.py (PASS 7):
//   A = tr(x), B = tr(y), C = tr(xy)   -- DOUBLED traces. A carrier limb is a numerator
//     over 2, so tr(q) = 2.Re(q) IS THE LIMB PAIR ITSELF: no division, no readout shift.
//     That is why there is no RHO_SCALE and no 18-bit mantissa anywhere in this file.
//   J = A^2 + B^2 + C^2 - A.B.C,  and J = 2 + tr([x,y]) -- 0 violations on all 14,400
//     ordered pairs, with the commutator trace computed INDEPENDENTLY of A,B,C.
//   (J-2)/2 lands on a carrier shell 9 OF 9: the top's value set IS the nine-valued dot.
//
// ⛔ WHAT I DECLINED TO BUILD, AND WHY IT IS RECORDED HERE: I was going to emit the force
//   CLASS as N(w) = a^2 + ab - b^2, the Galois invariant (131530Z). zforce_class.sv ALREADY
//   takes w_a,w_b as INPUTS and computes cls = (w_b!=0) ? 3 : (2-|a|) from them -- already
//   content-addressed, and host/r12_partner_sets.py gates that decode as the SAME partition
//   [2,30,40,48] as the norm. A norm version is a MORE EXPENSIVE route to a function already
//   computed by a compare and a subtract. The assessment gate's own words: "if the honest
//   answer to NECESSITY is 'the geometry already has it', the correct action is NOT to write
//   the file. It is to say so and stop." Said, stopped. The TOP is what was missing.
//
// ⛔⛔ THE COST, ADMITTED UP FRONT AND NOT HIDDEN: one Z[phi] multiply
//   (a,b)(c,d) = (ac + bd, ad + bc + bd) is FOUR integer multiplies and THREE adds. J needs
//   FIVE of them (A^2, B^2, C^2, A.B, (A.B).C) => 20 int-mult + 15 adds. The spec budgets
//   128 int-mult/tick so this is IN BUDGET, but THE CLAIM FOR THIS MODULE IS NATIVITY AND
//   NO-INDEX, *NOT* AREA (132130Z). Saying otherwise would repeat 101221Z's "the literal
//   multiply is free" -- retracted, real cost 484 LUT.
//   ⚑ The saving grace is that the operands are TINY: measured limb ranges are a in [-2,2]
//     and b in [-1,1] (132130Z), i.e. 3 and 2 bits signed. 3x3 products should map to LUTs,
//     not DSPs. THAT IS A PREDICTION; -max_dsp 0 is set and a failure to meet it is a
//     RESULT to report, not a knob to retune.
//
// ⚑ BUILT AS A PAIR with ztop_inj.sv, per the convention on this machine
//   (icosian-216-machine/rtl: cell6_4/cell6_inj, ring216_4/ring216_inj). With inj_arm low
//   the twin must be BIT-IDENTICAL to this module, or the pair is a lie.
// ⚠ NO CLAIM THAT J IS F11's curv_e -- Jip lists that identification as NOT ESTABLISHED.
// ⛔ NO SILICON. Synthesis for area only; nothing is programmed.
`default_nettype none

// One Z[phi] multiply: (a1,b1)*(a2,b2) = (a1a2 + b1b2, a1b2 + a2b1 + b1b2), from phi^2 = phi+1.
// ⛔ The +b1b2 in the SECOND limb is the whole content of phi^2 = phi + 1. Dropping it is a
//   planted fault in the testbench precisely because it looks like a typo and is not.
module zphi_mul #(
    parameter int IW = 8,
    parameter int OW = 2*IW + 2
) (
    input  wire signed [IW-1:0] a1,
    input  wire signed [IW-1:0] b1,
    input  wire signed [IW-1:0] a2,
    input  wire signed [IW-1:0] b2,
    output logic signed [OW-1:0] a_out,
    output logic signed [OW-1:0] b_out
);
  // ⛔ ONE always_comb PER OUTPUT. A single always_comb writing several outputs is the
  //   pattern that hid a defect in an earlier module; zforce_class.sv carries the same note.
  always_comb a_out = $signed(a1) * $signed(a2) + $signed(b1) * $signed(b2);
  always_comb b_out = $signed(a1) * $signed(b2) + $signed(a2) * $signed(b1)
                    + $signed(b1) * $signed(b2);
endmodule


module ztop #(
    // LW must hold a doubled trace. Measured: a in [-2,2], b in [-1,1] => 3 bits is enough
    // for the INPUT, but J accumulates to 4^r scale so the output width is separate.
    parameter int LW = 4,
    parameter int JW = 6 * LW + 8
) (
    input  wire signed [LW-1:0] a_a,   // A = tr(x)   limb a
    input  wire signed [LW-1:0] a_b,   //             limb b
    input  wire signed [LW-1:0] b_a,   // B = tr(y)
    input  wire signed [LW-1:0] b_b,
    input  wire signed [LW-1:0] c_a,   // C = tr(xy)
    input  wire signed [LW-1:0] c_b,

    output logic signed [JW-1:0] j_a,  // J = A^2+B^2+C^2-ABC, limb a
    output logic signed [JW-1:0] j_b,  //                      limb b
    // ⚑ (J-2)/2 is the physically useful half -- 132100Z showed J's value set IS the
    //   nine-valued dot. Brought out as a PORT: an unobserved output is a removable
    //   output (zforce4.sv:103).
    output logic signed [JW-1:0] w_a,  // w = (J-2)/2 as a DOUBLED limb, i.e. J-2 itself
    output logic signed [JW-1:0] w_b
);
  localparam int MW = 2 * LW + 2;
  localparam int PW = 2 * MW + 2;

  // ---- the three squares
  logic signed [MW-1:0] aa_a, aa_b, bb_a, bb_b, cc_a, cc_b;
  zphi_mul #(.IW(LW), .OW(MW)) u_aa (.a1(a_a), .b1(a_b), .a2(a_a), .b2(a_b),
                                     .a_out(aa_a), .b_out(aa_b));
  zphi_mul #(.IW(LW), .OW(MW)) u_bb (.a1(b_a), .b1(b_b), .a2(b_a), .b2(b_b),
                                     .a_out(bb_a), .b_out(bb_b));
  zphi_mul #(.IW(LW), .OW(MW)) u_cc (.a1(c_a), .b1(c_b), .a2(c_a), .b2(c_b),
                                     .a_out(cc_a), .b_out(cc_b));

  // ---- the triple product A.B.C, left-associated: (A.B).C
  logic signed [MW-1:0] ab_a, ab_b;
  zphi_mul #(.IW(LW), .OW(MW)) u_ab (.a1(a_a), .b1(a_b), .a2(b_a), .b2(b_b),
                                     .a_out(ab_a), .b_out(ab_b));
  logic signed [PW-1:0] abc_a, abc_b;
  zphi_mul #(.IW(MW), .OW(PW)) u_abc (.a1(ab_a), .b1(ab_b),
                                      .a2(MW'($signed(c_a))), .b2(MW'($signed(c_b))),
                                      .a_out(abc_a), .b_out(abc_b));

  always_comb j_a = JW'($signed(aa_a)) + JW'($signed(bb_a)) + JW'($signed(cc_a))
                  - JW'($signed(abc_a));
  always_comb j_b = JW'($signed(aa_b)) + JW'($signed(bb_b)) + JW'($signed(cc_b))
                  - JW'($signed(abc_b));

  // w = J - 2 is the DOUBLED commutator trace: J = 2 + tr([x,y]), and tr is already doubled,
  // so no halving happens here either. The division by 2 the name (J-2)/2 suggests is the
  // SAME doubling that made tr(q) the limb pair -- it never appears in the datapath.
  always_comb w_a = j_a - JW'(2);
  always_comb w_b = j_b;
endmodule

`default_nettype wire
