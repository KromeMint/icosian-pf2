// zsep_bad.sv -- PLANTED CONTROL. ⛔ NEVER INSTANTIATE IN A TOP.
//
// This is zsep with ONE thing changed, and the one thing is THE MISTAKE I ALMOST MADE:
// the geometry factor comes from a 9-ENTRY LITERAL TABLE INDEXED BY `shell`, filled in the
// order I wrote in zsep's header before measuring -- which was BACKWARDS.
//
// ⚑⚑ SO THIS DOES NOT JUST PROVE THE GATES DISCRIMINATE. IT PRICES AN ARCHITECTURAL RULE.
//   zsep computes ga/gb from ca/cb, the dot's own limbs, and I justified that as "THE DATUM
//   IS ITS OWN ADDRESS." Then I mislabelled the shell order in my own comment and the
//   measurement caught me. An INDEX can carry a labelling error all the way into silicon;
//   a COMPUTED VALUE cannot. This module is the difference, built and measurable.
//
// ⛔ If tb_zsep's closed-form gates do NOT catch this, the gates are decoration and zsep's
//   "0 failures" means nothing. That is the whole reason this file exists.
`default_nettype none

module zsep_bad #(
    parameter int WL = 3,
    parameter int W  = 24
) (
    input  var logic signed [WL-1:0] n1a [0:3], n1b [0:3],
    input  var logic signed [WL-1:0] n2a [0:3], n2b [0:3],
    input  var logic signed [W-1:0]  r1a, r1b,
    input  var logic signed [W-1:0]  r2a, r2b,
    input  var logic signed [7:0]    e1, e2,
    output var logic signed [W-1:0]  d2a, d2b,
    output var logic signed [7:0]    esep,
    output var logic [3:0]           shell,
    output var logic signed [W-1:0]  sq_a, sq_b,
    output var logic signed [W-1:0]  cr_a, cr_b,
    output var logic                 ovf
);

  logic signed [3:0] ca, cb;
  zdot #(.WL(WL), .WD(4)) u_dot (
      .q1a(n1a), .q1b(n1b), .q2a(n2a), .q2b(n2b),
      .ca(ca), .cb(cb), .shell(shell));

  // ⛔ THE PLANTED FAULT: a NAME standing in for a PLACE. The table is indexed by `shell`
  //   and filled in the order I assumed instead of the order measured, so the ANTIPODE and
  //   COLLINEAR rows are SWAPPED -- along with every mirrored pair.
  logic signed [3:0] ga, gb;
  always_comb begin
    case (shell)
      4'd0: begin ga =  4'sd4; gb =  4'sd0; end   // should be (0,0): COLLINEAR
      4'd1: begin ga =  4'sd2; gb =  4'sd1; end
      4'd2: begin ga =  4'sd3; gb =  4'sd0; end
      4'd3: begin ga =  4'sd1; gb =  4'sd1; end
      4'd4: begin ga =  4'sd2; gb =  4'sd0; end   // orthogonal happens to be self-mirror
      4'd5: begin ga =  4'sd3; gb = -4'sd1; end
      4'd6: begin ga =  4'sd1; gb =  4'sd0; end
      4'd7: begin ga =  4'sd2; gb = -4'sd1; end
      4'd8: begin ga =  4'sd0; gb =  4'sd0; end   // should be (4,0): ANTIPODE
      default: begin ga = 4'sd0; gb = 4'sd0; end
    endcase
  end

  logic signed [7:0]   ecommon;
  logic signed [W-1:0] a1, b1, a2, b2;
  always_comb begin
    ecommon = (e1 > e2) ? e1 : e2;
    a1 = r1a <<< (ecommon - e1);  b1 = r1b <<< (ecommon - e1);
    a2 = r2a <<< (ecommon - e2);  b2 = r2b <<< (ecommon - e2);
  end

  logic signed [W-1:0] da, db;
  always_comb begin
    da = a1 - a2;
    db = b1 - b2;
  end

  logic ovf_sq, ovf_cr;
  golden_mul #(.W(W)) u_sq (.a(da), .b(db), .c(da), .d(db),
                            .ya(sq_a), .yb(sq_b), .ovf(ovf_sq));
  golden_mul #(.W(W)) u_cr (.a(a1), .b(b1), .c(a2), .d(b2),
                            .ya(cr_a), .yb(cr_b), .ovf(ovf_cr));

  function automatic logic signed [W-1:0] mulsmall(logic signed [W-1:0] x,
                                                   logic signed [3:0]   k);
    case (k)
      4'sd0 : mulsmall =  '0;
      4'sd1 : mulsmall =  x;
      -4'sd1: mulsmall = -x;
      4'sd2 : mulsmall =  (x <<< 1);
      -4'sd2: mulsmall = -(x <<< 1);
      4'sd3 : mulsmall =  (x <<< 1) + x;
      -4'sd3: mulsmall = -((x <<< 1) + x);
      4'sd4 : mulsmall =  (x <<< 2);
      -4'sd4: mulsmall = -(x <<< 2);
      default: mulsmall = '0;
    endcase
  endfunction

  logic signed [W-1:0] ta, tb;
  always_comb begin
    ta = mulsmall(cr_a, ga) + mulsmall(cr_b, gb);
    tb = mulsmall(cr_a, gb) + mulsmall(cr_b, ga) + mulsmall(cr_b, gb);
  end

  always_comb begin
    d2a  = sq_a + ta;
    d2b  = sq_b + tb;
    esep = 8'(2 * ecommon);
    ovf  = ovf_sq | ovf_cr;
  end

endmodule
`default_nettype wire
