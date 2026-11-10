// =====================================================================================
// orbit_engine_z.sv -- THE ZERO-TABLE ORBIT ENGINE. The node travels as its LIMBS.
//
// WHY THIS EXISTS, AND WHY orbit_engine COULD NOT BE FIXED IN PLACE:
//   orbit_engine carries a 7-bit LABEL, so every datum it needs is looked up BY that label.
//     lab_q <= PERM[lab_q]        -- a 120-entry label->label TABLE for the tick
//     cls   = NODE_CLASS[lab_q]   -- a second, 240-bit label->class TABLE
//   Its header calls PERM "a FIXED WIRE LIST, 0 LUT of arithmetic". That is true of the
//   ARITHMETIC and false of the STRUCTURE: it is a phase->value table, which is the error
//   the standing order names. And wiring zforce_class into it would need a label->limb map,
//   i.e. a THIRD table.
//   ==> THE LABEL-CARRYING ARCHITECTURE FORCES THE TABLES.
//       NO INDEX. THE DATUM IS ITS OWN ADDRESS. So carry the limbs.
//
// WHAT THAT BUYS, STRUCTURALLY:
//   ANGLE  = ztick8: C(q) = g5.q.g6 as 18 ADDS and one exact >>>1 on 8 limbs x 3 bits
//            = 24 bits of state. 0 multipliers, 0 DSP, 0 tables. ord(C)=30 so it RETURNS.
//   FORCE  = zforce_class: cls = (w_b != 0) ? 3 : 2 - |w_a|, read off the node's OWN w limb.
//            M135 measured that this IS rho_hat's own invariance group -- rho_hat is a
//            function of the TRACE, invariant under negation (the antipode) and Galois:
//            nine traces -> five up to sign -> FOUR up to Galois, partition [2,30,40,48],
//            each orbit carrying exactly one table value.
//   RADIUS = fib_lane_shift, unchanged.
//   G_nat  = phi^2 as TWO ADDS, (a,b)->(b,a+b) twice. Carried over unchanged; already right.
//
// ⛔⛔ THE LIMB CONVENTION WAS AMBIGUOUS AND IS DECLARED HERE, NOT ASSUMED.
//   ztick8's interface is `v[0:7]` with NO statement of which limb is which. I reproduced
//   its eight rows from the group and found TWELVE distinct (g5, g6, flattening) hits, with
//   the w limb landing at v[0:1], v[2:3], v[4:5] AND v[6:7] depending on the hit. The matrix
//   does not pin the convention, so reading the w limb from v[0:1] on faith would be a GUESS
//   -- the same species as the 81/120 numbering defect, one top down.
//
//   DECLARED CONVENTION (the hit with g5 = node 79, g6 = node 67, interleaved):
//       v[0] = w_a   v[1] = w_b     <-- THE TRACE. zforce_class reads this pair.
//       v[2] = y_a   v[3] = y_b
//       v[4] = z_a   v[5] = z_b
//       v[6] = x_a   v[7] = x_b
//   GATED, not trusted: tb_orbit_engine_z requires the class decode on v[0:1] to match
//   ELEMENT ORDER 120/120. A wrong convention cannot pass that, because the class is a
//   function of the trace and no other component reproduces the [2,40,30,48] census.
//
// ⚑ ztick8's `exact` is a free correctness check on every tick (each row's pre-shift sum
//   must be even). It is BROUGHT OUT, not tied off -- an unobserved output is a removable
//   output (M114), and tappability is a correctness property.
//
// ⚠ RESIDUAL, STATED NOT HIDDEN: the four rho_hat MAGNITUDES are still literals inside
//   zforce_class. M135 closed the partition, the invariance group, both partner sets
//   (the 720 edge-link 5-cycles and the triangles) and Lambda/kappa/gap/G_nat. It did NOT
//   close the scalar map from a trace-orbit to its deficit value, and tg_force.py -- which
//   the force table names as its generator -- has never existed in git. Unchanged here.
// =====================================================================================
`default_nettype none

module orbit_engine_z #(
    parameter int W  = 20,          // radius limb width
    parameter int NC = 30,          // radial cell count
    parameter int LW = 3,           // carrier limb width; measured range is [-2,2]
    parameter bit FORCE_EN = 1'b1
) (
    input  var logic clk, rst,
    input  var logic tick_en,                       // advance the ANGLE
    input  var logic [1:0] rop,                     // radius: 0 HOLD 1 SEED 2 STEP 3 BACK
    input  var logic signed [W-1:0] seed_a, seed_b,
    // the node is SEEDED AS LIMBS. There is no label anywhere in this module.
    input  var logic signed [LW-1:0] node_init [0:7],
    input  var logic node_load,

    output var logic signed [LW-1:0] node [0:7],    // THE DIRECTION, as its own address
    output var logic                 tick_exact,    // ztick8's free evenness check
    output var logic                 tick_exact_sticky,
    output var logic signed [W-1:0]  r_a, r_b,      // the RADIUS, two limbs
    output var logic [5:0]           r_len,
    output var logic                 r_ovf,
    output var logic                 closed,        // returned to the seeded node
    // ---- THE FORCE
    output var logic [1:0]           cls,
    output var logic                 cls_valid,
    output var logic signed [17:0]   rho_hat,
    output var logic signed [25:0]   deficit
);

  // ---- THE ANGLE: 18 adds. No table.
  logic signed [LW-1:0] q [0:7];
  logic signed [LW-1:0] q0 [0:7];
  logic signed [LW-1:0] qn [0:7];
  logic ex;

  ztick8 #(.LW(LW)) u_tick (.v(q), .o(qn), .exact(ex));

  always_ff @(posedge clk) begin
    if (rst) begin
      for (int i = 0; i < 8; i++) begin q[i] <= '0; q0[i] <= '0; end
      tick_exact_sticky <= 1'b0;
    end else if (node_load) begin
      for (int i = 0; i < 8; i++) begin q[i] <= node_init[i]; q0[i] <= node_init[i]; end
      tick_exact_sticky <= 1'b0;
    end else if (tick_en) begin
      for (int i = 0; i < 8; i++) q[i] <= qn[i];
      // ⛔ STICKY: a single inexact tick must not be erasable by the next good one.
      if (!ex) tick_exact_sticky <= 1'b1;
    end
  end

  always_comb for (int i = 0; i < 8; i++) node[i] = q[i];
  assign tick_exact = ex;

  // ⚑ ONE always_comb PER OUTPUT. M114: a single block writing an unpacked array AND a
  //   scalar made -debug off and -debug typical give OPPOSITE verdicts.
  logic c_eq;
  always_comb begin
    c_eq = 1'b1;
    for (int i = 0; i < 8; i++) if (q[i] != q0[i]) c_eq = 1'b0;
  end
  assign closed = c_eq;

  // ---- THE FORCE: a decode of the node's OWN TRACE. v[0:1] is the w limb pair by the
  //      DECLARED convention above, and the TB gates that at 120/120 vs element order.
  logic [1:0]        cls_i;
  logic signed [17:0] ra_i, rb_i;
  logic              cv_i;
  zforce_class #(.LW(LW)) u_force (
      .w_a(q[0]), .w_b(q[1]),
      .cls(cls_i), .rho_a(ra_i), .rho_b(rb_i), .class_valid(cv_i)
  );
  assign cls       = cls_i;
  assign cls_valid = cv_i;

  logic signed [17:0] ra_, rb_;
  always_comb ra_ = FORCE_EN ? ra_i : 18'sd0;
  always_comb rb_ = FORCE_EN ? rb_i : 18'sd0;
  assign rho_hat = ra_;

  // phi^2 * (a + b*phi): one phi-step is (a,b)->(b,a+b); twice gives (a+b, a+2b). TWO ADDS.
  wire signed [19:0] p1a = 20'(rb_);
  wire signed [19:0] p1b = 20'(ra_) + 20'(rb_);
  wire signed [20:0] p2a = 21'(p1b);
  wire signed [20:0] p2b = 21'(p1a) + 21'(p1b);
  assign deficit = FORCE_EN ? (26'(p2a) + 26'(p2b)) : 26'sd0;

  // ---- THE RADIUS
  logic signed [W-1:0] ha, hb, ta, tb;
  logic [3:0] ovfl;
  fib_lane_shift #(.W(W), .NL(4), .NC(NC)) u_rad (
    .clk(clk), .rst(rst), .op(rop), .lane(2'd0),
    .seed_a(seed_a), .seed_b(seed_b),
    .head_a0(ha), .head_b0(hb), .tail_a0(ta), .tail_b0(tb),
    .len0(r_len), .ovf_lane(ovfl));
  assign r_a = ha; assign r_b = hb; assign r_ovf = ovfl[0];

endmodule

`default_nettype wire
