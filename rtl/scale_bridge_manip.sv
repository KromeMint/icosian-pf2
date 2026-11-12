// scale_bridge_manip.sv -- THE ONE DECLARED DIMENSIONAL CHOICE. GENERATED.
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
    parameter int MW        = 40,
    parameter longint unsigned EDGE_MANT = 64'd293322909392,
    parameter int EDGE_SEXP = 79,
    parameter int HOPW      = 4,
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
