// =====================================================================================
// zforce_class.sv -- THE FORCE CLASS IS A DECODE OF THE NODE'S OWN w LIMB.
//
// Replaces force_class.vh's NODE_CLASS[0:119] -- 240 bits of ROM indexed by node LABEL.
//
// WHY, AND IT IS NOT AREA. It is CORRECTNESS:
//   host/rho_hat_moments.py measured that NODE_CLASS is in the CORPUS's node order and not
//   mine. Partition sizes agree exactly ({0:2, 1:40, 2:30, 3:48} both) but INDEX agreement
//   is 39/120 against a chance expectation of 40.07/120 -- indistinguishable from random.
//   Driving this engine with host node labels read the WRONG CLASS for ~81 of 120 nodes,
//   and NO correctness suite could pose that question: every class value is a legal value,
//   so there is no illegal output to trip on. Only the exact-zero dipole saw it.
//
//   ==> A LABEL-INDEXED TABLE INHERITS WHOEVER'S NUMBERING BUILT IT.
//       A LIMB DECODE CANNOT, BECAUSE THE LIMB TRAVELS WITH THE NODE.
//
// THE GEOMETRY THAT MAKES THIS FREE:
//   The conjugacy class of a node in 2I is fixed by its TRACE, and for a unit quaternion
//   the trace IS the w component. So the class is a property the NODE CARRIES, never a
//   fact about its index. Measured on the plate: each of the nine distinct w limb pairs
//   carries exactly ONE class.
//
//     w limb (numerator over 2)      orders      class    nodes
//       (+-2, 0)   w = +-1            1, 2         0        2
//       (+-1, 0)   w = +-1/2          3, 6         1       40
//       ( 0,  0)   w = 0              4            2       30
//       ( 0,+-1) (+-1,-+1)            5, 10        3       48
//
//   b != 0 lands in class 3; otherwise |a| in {0,1,2} selects class {2,1,0}. Hence:
//
//       cls = (b != 0) ? 2'd3 : (2'd2 - |a|)
//
//   MEASURED 120/120 against element order computed from the group -- not against the
//   table. The group is the authority: if the old table and this decode disagreed, THE
//   DECODE WOULD BE RIGHT.
//
//   CONTROLS, ALL FIRE:  2-|a| ignoring b -> 72/120 · |a| for 2-|a| -> 88/120 ·
//                        constant 2 for 3 -> 72/120 · guard inverted -> 0/120.
//   AND ONE CONTROL DID NOT FIRE, WHICH IS ITSELF THE RESULT: dropping a `b==0` guard on
//   class 0 still read 120/120, because no node has |a| = 2 with b != 0. The guard was
//   redundant, so this decode is simpler than the form I first wrote. Recorded rather
//   than deleted -- a control that cannot fire because its condition is vacuous is
//   information.
//
// WHAT THIS DOES *NOT* CHANGE: RHO_A / RHO_B / RHO_SCALE = 2^10 are carried over from
//   force_class.vh unmodified. Those were already native -- four values, dyadic scale, a
//   SHIFT and not a fit -- and they are not what this replaces. Their residual stands:
//   the four values originate in the other repo's tg_force.py and nothing re-derives them
//   at build time.
//
// NO INDEX. THE DATUM IS ITS OWN ADDRESS.
// =====================================================================================
`default_nettype none

module zforce_class #(
    // Width of a w-limb component. The plate needs a in [-2,2], b in [-1,1], so 3 bits
    // signed is sufficient and the default is deliberately not rounded up.
    parameter int LW = 3
) (
    // The w limb of the current node, as a Z[phi] pair over 2: w = (a + b*phi)/2.
    input  wire signed [LW-1:0] w_a,
    input  wire signed [LW-1:0] w_b,

    output logic        [1:0]   cls,
    output logic signed [17:0]  rho_a,
    output logic signed [17:0]  rho_b,
    // HIGH when (w_a, w_b) is one of the plate's nine legal w limbs. An out-of-plate limb
    // would otherwise decode silently to class 3; this gives that case a READER.
    output logic                class_valid
);

  // rho_hat per class, as Z[phi] limb pairs over RHO_SCALE. CARRIED OVER UNCHANGED.
  // RHO_SCALE = 1024 = 2^10 -- A SHIFT, NOT A FIT.
  localparam int RHO_SCALE = 1024;
  localparam logic signed [17:0] RHO_A [0:3] = '{ 18'sd705, -18'sd2865,  -18'sd968,  -18'sd942};
  localparam logic signed [17:0] RHO_B [0:3] = '{-18'sd1062,  18'sd1827,   18'sd754,   18'sd464};

  // |a| over the plate's range: a in [-2,2], so two bits suffice.
  logic [1:0] abs_a;
  always_comb abs_a = w_a[LW-1] ? 2'(-w_a) : 2'(w_a);

  // ⛔ ONE always_comb PER OUTPUT. A single always_comb writing several outputs is what
  //    made -debug off and -debug typical give OPPOSITE verdicts (M114): the optimiser
  //    produced correct arrays and literally X for a scalar written in the same block.
  always_comb cls = (w_b != '0) ? 2'd3 : (2'd2 - abs_a);

  always_comb rho_a = RHO_A[cls];
  always_comb rho_b = RHO_B[cls];

  // The nine legal w limbs, stated positively rather than as a denylist of bad ones.
  always_comb begin
    unique case ({w_b != '0, abs_a})
      {1'b0, 2'd0},                       // (0,0)        order 4
      {1'b0, 2'd1},                       // (+-1, 0)     orders 3, 6
      {1'b0, 2'd2}: class_valid = 1'b1;   // (+-2, 0)     orders 1, 2
      {1'b1, 2'd0},                       // (0, +-1)     orders 5, 10
      {1'b1, 2'd1}: class_valid = 1'b1;   // (+-1, -+1)   orders 5, 10
      default:      class_valid = 1'b0;   // |a| = 2 with b != 0 occurs on NO node
    endcase
  end

endmodule

`default_nettype wire
