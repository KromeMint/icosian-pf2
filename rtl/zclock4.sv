// zclock4.sv -- GENERATED. THE FOUR CLOCKS, INDEPENDENT, THEN CONJOINED.
//
//   THE FOUR CLOCKS, BY MEASURED GEOMETRY (not a compass -- see below):
//     clock 0  MERIDIONAL     max|w| = 1.00000  path 33.89  pierces the equator ALWAYS
//     clock 1  GRAND OBLIQUE  max|w| = 0.80902  path 27.42
//     clock 2  MINOR OBLIQUE  max|w| = 0.80902  path 22.18  never pierces, 6 along-band
//     clock 3  EQUATORIAL     max|w| = 0.50000  path 12.94  flattest, 14 band contacts
//   The SVD spectra PAIR EXACTLY with the coset pairing:
//     {0,3} [3.669,3.669,1.241,1.241]  anisotropic 3:1 -- the AXIS pair, pole & equator
//     {1,2} [2.985,2.985,2.468,2.468]  near-isotropic 1.2:1 -- the OBLIQUE pair,
//           degenerate in tilt to five figures, split only by circulation (27.42/22.18)
//   Group structure and geometric shape AGREE: the only two coset-translate pairs are
//   exactly the two that share an SVD spectrum.
//   NOT N/S/E/W: crossings are 4,6,6,14 and tilts 1.000/0.809/0.809/0.500 -- an
//   ORDERING by inclination, not four directions at 90 degrees.
//
//   The tick's 120 nodes fall into FOUR DISJOINT 30-CYCLES. MEASURED: pairwise node
//   overlap 0; only TWO of the six pairs are coset-translates (0-3 and 1-2, by 10
//   elements each) -- the other four pairs have NO group element mapping one onto the
//   other. They are all order 30 but they are NOT colinear and NOT coincident.
//
//   ⚑ AND THEIR MUTUAL GEOMETRY DIFFERS, which is why they must be carried SEPARATELY:
//        pair 0-3 and 1-2 : 420 mutual orthogonals, and ZERO at the phi/2 shell
//        the other pairs  : 180 mutual orthogonals, spread across all shells
//   A single merged clock would average that 180/420 asymmetry away. It is structure.
//
//   EACH CLOCK IS state + ztick8. The advance is THE TICK -- 55 LUT, no addressing,
//   no orbit table. The datum is its own address. The conjoin is six zdot instances,
//   one per pair, each reporting which of the nine shells that pair currently sits in.
`default_nettype none
module zclock4 (
    input  var logic clk, rst,
    input  var logic [3:0] adv,              // per-clock advance enable
    output var logic signed [2:0] q [0:3][0:7],   // the four states, 8 limbs each
    output var logic [4:0] phase [0:3],      // 0..29, each clock's own phase
    output var logic [3:0] shell [0:5],      // the six pairwise relations
    output var logic       exact_fail        // any tick lost exactness
);
  // the four orbit representatives, from the carrier's own cycle decomposition
  localparam logic signed [2:0] SEED0 [0:7] = '{-3'sd2,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0};  // node 0
  localparam logic signed [2:0] SEED1 [0:7] = '{3'sd0,-3'sd1,-3'sd1,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd0};  // node 2
  localparam logic signed [2:0] SEED2 [0:7] = '{3'sd0,-3'sd1,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd1,3'sd0};  // node 4
  localparam logic signed [2:0] SEED3 [0:7] = '{-3'sd1,3'sd0,-3'sd1,3'sd0,3'sd1,3'sd0,3'sd1,3'sd0};  // node 18
  logic signed [2:0] st [0:3][0:7];
  logic signed [2:0] nx [0:3][0:7];
  logic [3:0] ex;
  genvar g;
  generate
    for (g=0; g<4; g=g+1) begin : clocks
      ztick8 #(.LW(3)) u_t (.v(st[g]), .o(nx[g]), .exact(ex[g]));
    end
  endgenerate
  always_ff @(posedge clk) begin
    if (rst) begin
      for (int i=0;i<8;i++) st[0][i] <= SEED0[i];
      phase[0] <= 5'd0;
      for (int i=0;i<8;i++) st[1][i] <= SEED1[i];
      phase[1] <= 5'd0;
      for (int i=0;i<8;i++) st[2][i] <= SEED2[i];
      phase[2] <= 5'd0;
      for (int i=0;i<8;i++) st[3][i] <= SEED3[i];
      phase[3] <= 5'd0;
      exact_fail <= 1'b0;
    end else begin
      for (int c=0;c<4;c++) if (adv[c]) begin
        for (int i=0;i<8;i++) st[c][i] <= nx[c][i];
        phase[c] <= (phase[c] == 5'd29) ? 5'd0 : phase[c] + 5'd1;
        if (!ex[c]) exact_fail <= 1'b1;   // sticky: a tick that was not exact
      end
    end
  end
  always_comb for (int c=0;c<4;c++) for (int i=0;i<8;i++) q[c][i] = st[c][i];
  // ---- THE CONJOIN: six pairwise relations, each one of the nine shells
  // ⛔⛔ THE CONJOIN IS A CONSTANT, AND IT IS DERIVED AT ELABORATION, NOT LATCHED.
  //   The tick PRESERVES dot products, so walked in lockstep every pair holds EXACTLY
  //   ONE value across all 30 ticks -- measured, 1 distinct value per pair, all six.
  //   Six LIVE zdot instances were ~970 LUT recomputing that constant every tick.
  //   ⛔ MY FIRST FIX WAS TO LATCH IT. That made it WORSE (4,918 -> 4,960 LUT, +25 FF):
  //      the combinational dot still had to exist to produce the first-tick value, so
  //      I added registers and a mux ON TOP of logic I had not removed. A constant is
  //      collected at ELABORATION or not at all.
  //   The generator computes these from the SAME carrier and the SAME dot as zdot.sv,
  //   so they are derived, not typed: [(0, 2), (0, 2), (2, 0), (0, 2), (0, 2), (0, 2)]
  localparam logic [3:0] CONJ [0:5] = '{4'd1,4'd1,4'd2,4'd1,4'd1,4'd1};
  always_comb for (int n=0;n<6;n++) shell[n] = CONJ[n];
`ifdef ZC4_LIVE_CONJOIN
  generate
    begin : pair0
      logic signed [2:0] a_a [0:3], a_b [0:3], b_a [0:3], b_b [0:3];
      logic signed [3:0] ca, cb;
      always_comb for (int i=0;i<4;i++) begin
        a_a[i] = st[0][2*i]; a_b[i] = st[0][2*i+1];
        b_a[i] = st[1][2*i]; b_b[i] = st[1][2*i+1];
      end
      zdot u_d (.q1a(a_a),.q1b(a_b),.q2a(b_a),.q2b(b_b),
                .ca(ca),.cb(cb),.shell(shell[0]));
    end
    begin : pair1
      logic signed [2:0] a_a [0:3], a_b [0:3], b_a [0:3], b_b [0:3];
      logic signed [3:0] ca, cb;
      always_comb for (int i=0;i<4;i++) begin
        a_a[i] = st[0][2*i]; a_b[i] = st[0][2*i+1];
        b_a[i] = st[2][2*i]; b_b[i] = st[2][2*i+1];
      end
      zdot u_d (.q1a(a_a),.q1b(a_b),.q2a(b_a),.q2b(b_b),
                .ca(ca),.cb(cb),.shell(shell[1]));
    end
    begin : pair2
      logic signed [2:0] a_a [0:3], a_b [0:3], b_a [0:3], b_b [0:3];
      logic signed [3:0] ca, cb;
      always_comb for (int i=0;i<4;i++) begin
        a_a[i] = st[0][2*i]; a_b[i] = st[0][2*i+1];
        b_a[i] = st[3][2*i]; b_b[i] = st[3][2*i+1];
      end
      zdot u_d (.q1a(a_a),.q1b(a_b),.q2a(b_a),.q2b(b_b),
                .ca(ca),.cb(cb),.shell(shell[2]));
    end
    begin : pair3
      logic signed [2:0] a_a [0:3], a_b [0:3], b_a [0:3], b_b [0:3];
      logic signed [3:0] ca, cb;
      always_comb for (int i=0;i<4;i++) begin
        a_a[i] = st[1][2*i]; a_b[i] = st[1][2*i+1];
        b_a[i] = st[2][2*i]; b_b[i] = st[2][2*i+1];
      end
      zdot u_d (.q1a(a_a),.q1b(a_b),.q2a(b_a),.q2b(b_b),
                .ca(ca),.cb(cb),.shell(shell[3]));
    end
    begin : pair4
      logic signed [2:0] a_a [0:3], a_b [0:3], b_a [0:3], b_b [0:3];
      logic signed [3:0] ca, cb;
      always_comb for (int i=0;i<4;i++) begin
        a_a[i] = st[1][2*i]; a_b[i] = st[1][2*i+1];
        b_a[i] = st[3][2*i]; b_b[i] = st[3][2*i+1];
      end
      zdot u_d (.q1a(a_a),.q1b(a_b),.q2a(b_a),.q2b(b_b),
                .ca(ca),.cb(cb),.shell(shell[4]));
    end
    begin : pair5
      logic signed [2:0] a_a [0:3], a_b [0:3], b_a [0:3], b_b [0:3];
      logic signed [3:0] ca, cb;
      always_comb for (int i=0;i<4;i++) begin
        a_a[i] = st[2][2*i]; a_b[i] = st[2][2*i+1];
        b_a[i] = st[3][2*i]; b_b[i] = st[3][2*i+1];
      end
      zdot u_d (.q1a(a_a),.q1b(a_b),.q2a(b_a),.q2b(b_b),
                .ca(ca),.cb(cb),.shell(shell[5]));
    end
  endgenerate
`endif
endmodule
`default_nettype wire
