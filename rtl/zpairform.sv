// zpairform.sv -- THE COMPLETE PAIR-FORM DATAPATH, in exact integers.
//   M50 MEASURED:  A*C^k + B*C^-k == (1/2)[ (C^k + C^-k) + s*(C^k - C^-k) ],  s = sqrt(1-e^2)
//   so the SUM arm carries coefficient exactly 1 (free) and ALL the eccentricity rides on ONE
//   constant s multiplying ONE arm. This module is that sentence as a netlist:
//     zpair8  -> the two counter-rotating arms + their sum and difference   (M51/M52)
//     golden_mul_cp x4 -> s * (difference), s as an ELABORATION LITERAL     (pre-existing)
//     add + exact >>> 1
// ⚑ EVERYTHING STAYS INTEGRAL. The output is the NUMERATOR over 2^(W+1); the host divides only
//   to compare. `a + b*phi` is never formed (M54 showed why hardware must not).
// ⛔ s MUST be given at a width where golden_mul_cp's ovf CANNOT fire -- M58 enumerated that as
//   W >= 13 for the Ws=10 literals. Asserted at elaboration, not assumed in a comment.
`default_nettype none
module zpairform #(
    parameter int LW = 3,      // carrier limb bits
    parameter int W  = 18,     // datapath bits for the scaled product
    parameter int SA = 867,    // s numerator, a-limb   (Ws = 10)
    parameter int SB = 97,     // s numerator, phi-limb
    parameter int WS = 10,     // s denominator exponent
    parameter int NORM = 4     // golden_norm chain depth: steps taken per phase
) (
    input  var logic clk, rst, en,
    input  var logic signed [LW-1:0] seed [0:7],
    // ⚑⚑⚑ THE AMPLITUDE IS AN EXPONENT, NOT A MANTISSA. `num` is no longer a numerator
    //   over a FIXED 2^(WS+1): it is (8 ℤ[φ] limbs) / 2^nscale with nscale TRACKED.
    //   golden_norm (the CO's module, imported UNMODIFIED) shifts all eight lanes and
    //   decrements the exponent when every lane is even -- THE VALUE IS UNCHANGED.
    //   s1*s2 is then an exponent ADD, s^2 a shift, 1/s a negate.
    // ⚑ MEASURED on the 1,440 real num integers from M115's six-body run: the normaliser
    //   fires on 116 of 180 phases (64.4%), and up to 13 successive halvings are available
    //   -- the 18-bit numerator was carrying up to 13 bits of pure padding. EMB and Ceres
    //   fire at EVERY phase.
    // ⛔ nscale is NOT optional metadata, it is half the number. Emitting the limbs without
    //   it would make the value unrecoverable, i.e. strictly worse than the fixed scale.
    output var logic signed [W-1:0]  num  [0:7],   // numerator over 2^nscale
    output var logic signed [7:0]    nscale,
    output var logic [NORM-1:0]      norm_did,     // which chain stages fired (tappable)
    output var logic                 exact_fail
);
  if (W < 13) $error("zpairform: W must be >= 13 or golden_mul_cp's ovf can fire (M58)");

  logic signed [LW-1:0] qu [0:7], qd [0:7];
  logic signed [LW:0]   sum [0:7], dif [0:7];
  logic coincide, pf;
  zpair8 #(.LW(LW)) u_pair (.clk(clk), .rst(rst), .en(en), .seed(seed),
                            .qu(qu), .qd(qd), .sum(sum), .diff(dif),
                            .coincide(coincide), .exact_fail(pf));

  // s * (difference), one golden multiply per Z[phi] component. s is a LITERAL.
  // ⛔ ovf LEFT UNCONNECTED, 090408Z. M58 measured that golden_mul_cp's 2W-bit ovf compare
  //   CANNOT FIRE here and sits on the critical path; its own ruling was "fix at the CALL
  //   SITE, not in the verified module" -- and that ruling had never been applied in this
  //   file. `dif` is at most 4 in magnitude and s is a WS-bit literal, so the product is
  //   bounded by ~12*2^WS; the W >= 13 elaboration check above is the constraint.
  logic signed [W-1:0] pa [0:3], pb [0:3];
  for (genvar i = 0; i < 4; i++) begin : amp
    golden_mul_cp #(.W(W), .CA(SA), .CB(SB)) u (
      .x(W'(dif[2*i])), .y(W'(dif[2*i+1])), .ya(pa[i]), .yb(pb[i]), .ovf());
  end

  // raw = sum * 2^WS + s_num * diff      (the 1/2 is the host's, with the 2^WS)
  logic signed [W-1:0] raw [0:7];
  always_comb begin
    for (int i = 0; i < 4; i++) begin
      raw[2*i]   = (W'(sum[2*i])   <<< WS) + pa[i];
      raw[2*i+1] = (W'(sum[2*i+1]) <<< WS) + pb[i];
    end
  end

  // ------------------------------------------------- golden_norm: THE EXPONENT LANE
  // ⛔ golden_norm is the CO's module, instantiated UNMODIFIED. M57: my own
  //   `default_nettype none` leaked out of its file once and broke a module of his that
  //   was never at fault. I do not touch it; I wire it.
  // ⚑ ONE instance is ONE dyadic step. A CHAIN of NORM takes NORM steps in one phase, and
  //   each stage is a parity reduction + a mux + a decrement -- no multiply, no DSP.
  // ⛔ THE INVARIANT IS VALUE-PRESERVATION: num/2^nscale == raw/2^(WS+1) exactly, for every
  //   phase. That is checkable in INTEGERS, which is how it is checked -- no tolerance.
  localparam int SIN = WS + 1;                  // the fixed scale this used to carry
  logic signed [8*W-1:0] chain [0:NORM];
  logic signed [W-1:0]   schain [0:NORM];
  always_comb begin
    for (int i = 0; i < 8; i++) chain[0][i*W +: W] = raw[i];
    schain[0] = W'(SIN);
  end
  for (genvar g = 0; g < NORM; g++) begin : gn
    golden_norm #(.W(W)) u (
        .q_in (chain[g]),   .s_in (schain[g]),
        .q_out(chain[g+1]), .s_out(schain[g+1]),
        .did  (norm_did[g]));
  end
  always_comb begin
    for (int i = 0; i < 8; i++) num[i] = chain[NORM][i*W +: W];
    nscale = 8'(schain[NORM]);
  end
  always_ff @(posedge clk)
    if (rst) exact_fail <= 1'b0;
    else if (en) exact_fail <= exact_fail | pf;   // pf is the LIVE bit: the tick's exactness
endmodule

// ⛔ restore the default so this file's directive cannot leak (M57).
`default_nettype wire
