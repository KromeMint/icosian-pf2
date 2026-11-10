// tb_zphys.sv -- THE PAIR FORM AT SIX REAL SOLAR-SYSTEM ECCENTRICITIES.
//
// ⛔⛔⛔ THIS IS THE LINK I HAVE NEVER HAD. Everything to date is either HOST accuracy
//   (float Python vs DE441) or RTL STRUCTURE (shell census, fold, antipode, LUT, WNS).
//   Nothing joined them, so "the native machine is physically accurate" was a borrowed
//   credential -- the same error class as M112. This emits the numerator the RTL actually
//   computes, at the eccentricities the real planets actually have, for an INTEGER-EXACT
//   comparison against an oracle built independently on the host.
//
// ⚑ s = sqrt(1-e^2) = (SA + SB*phi)/2^WS, a LITERAL ℤ[φ] pair per body. MEASURED on the
//   host with density.py's best_pair at 10-bit limbs:
//     MERCURY e=0.2056503  (692,  811)/2^11  rel 2.212e-07
//     VENUS   e=0.0067446  (1019,-610)/2^5   rel 1.654e-07
//     EMB     e=0.0167573  (642,  236)/2^10  rel 1.903e-07
//     MARS    e=0.0935005  (517, -162)/2^8   rel 1.209e-07
//     JUPITER e=0.0487558  (827,  121)/2^10  rel 7.436e-08
//     CERES   e=0.0768747  (576,  906)/2^11  rel 3.399e-07
//   Every real eccentricity lands to ~1e-7 in TEN BITS, as adds and shifts.
//
// ⛔ THE OUTPUT IS AN INTEGER NUMERATOR, SO THERE IS NO TOLERANCE TO TUNE. Either it
//   matches the host exactly or it does not. A relative-error gate with a vanishing
//   denominator has burned me three times; an integer identity cannot.
// ⛔ The quantisation floor of s (~1e-7) is INVISIBLE here, because the host oracle uses
//   the same literal. Quote that floor from the host, never from a 0-mismatch here.
`timescale 1ns/1ps
module tb_zphys;
  localparam int LW = 3;
  localparam int W  = 18;
  localparam int NB = 6;          // bodies
  localparam int NC = 30;         // one full revolution of the tick
  // ⛔ priced: 195.25 LUT and 6.9 CARRY8 per stage. Default 1 -- deeper reclaims bits
  //   that nothing consumes until the inter-body separation exists.
  localparam int NORMD = 1;

  logic clk = 0, rst = 1, en = 0;
  logic signed [LW-1:0] seed [0:7];
  always #5 clk = ~clk;

  // the identity node: (2,0) in limb 0 is +1 over 2
  initial begin
    seed[0] = 3'sd2; seed[1] = 3'sd0;
    for (int i = 2; i < 8; i++) seed[i] = 3'sd0;
  end

  // ---- six instances, one per body. The literals ARE the physics.
  wire signed [W-1:0] num [0:NB-1][0:7];
  // ⛔ num WITHOUT nscale IS NOT A NUMBER. golden_norm (the CO's module) makes the
  //   amplitude an EXPONENT: the value is num/2^nscale. Both are read, both printed.
  wire signed [7:0]   nsc [0:NB-1];
  wire [NORMD-1:0]    nd  [0:NB-1];
  wire ef [0:NB-1];

  zpairform #(.LW(LW),.W(W),.SA( 692),.SB( 811),.WS(11),.NORM(NORMD)) b0 (
      .clk(clk),.rst(rst),.en(en),.seed(seed),.num(num[0]),.nscale(nsc[0]),.norm_did(nd[0]),.exact_fail(ef[0]));  // MERCURY
  zpairform #(.LW(LW),.W(W),.SA(1019),.SB(-610),.WS( 5),.NORM(NORMD)) b1 (
      .clk(clk),.rst(rst),.en(en),.seed(seed),.num(num[1]),.nscale(nsc[1]),.norm_did(nd[1]),.exact_fail(ef[1]));  // VENUS
  zpairform #(.LW(LW),.W(W),.SA( 642),.SB( 236),.WS(10),.NORM(NORMD)) b2 (
      .clk(clk),.rst(rst),.en(en),.seed(seed),.num(num[2]),.nscale(nsc[2]),.norm_did(nd[2]),.exact_fail(ef[2]));  // EMB
  zpairform #(.LW(LW),.W(W),.SA( 517),.SB(-162),.WS( 8),.NORM(NORMD)) b3 (
      .clk(clk),.rst(rst),.en(en),.seed(seed),.num(num[3]),.nscale(nsc[3]),.norm_did(nd[3]),.exact_fail(ef[3]));  // MARS
  zpairform #(.LW(LW),.W(W),.SA( 827),.SB( 121),.WS(10),.NORM(NORMD)) b4 (
      .clk(clk),.rst(rst),.en(en),.seed(seed),.num(num[4]),.nscale(nsc[4]),.norm_did(nd[4]),.exact_fail(ef[4]));  // JUPITER
  zpairform #(.LW(LW),.W(W),.SA( 576),.SB( 906),.WS(11),.NORM(NORMD)) b5 (
      .clk(clk),.rst(rst),.en(en),.seed(seed),.num(num[5]),.nscale(nsc[5]),.norm_did(nd[5]),.exact_fail(ef[5]));  // CERES

  // ⚑ a READER for every instance's exact_fail, so none can be pruned. The -debug hazard
  //   cost me a watch: an unobserved output is a REMOVABLE output.
  int ef_seen = 0;
  int nfire [0:NB-1];
  initial for (int i = 0; i < NB; i++) nfire[i] = 0;

  initial begin
    repeat (2) @(posedge clk);
    rst = 0; en = 1;
    for (int k = 0; k < NC; k++) begin
      #1;
      for (int b = 0; b < NB; b++) begin
        $write("ZPHYS %0d %0d %0d", b, k, nsc[b]);
        for (int i = 0; i < 8; i++) $write(" %0d", num[b][i]);
        $write("\n");
        if (|nd[b]) nfire[b]++;
        if (ef[b]) ef_seen++;
      end
      @(posedge clk);
    end
    #1;
    $display("ZPHYS_EF %0d  (must be 0: the tick's own exactness over all 6 bodies)", ef_seen);
    $display("ZPHYS_DONE %0d bodies x %0d phases x 8 limbs = %0d integers",
             NB, NC, NB*NC*8);
    // ⚑ the host predicted which bodies normalise at EVERY phase before this was built:
    //   EMB and CERES 30/30, the rest 14/30. An exact prediction is a real gate.
    $write("ZPHYS_NORM fired per body:");
    for (int b = 0; b < NB; b++) $write(" %0d", nfire[b]);
    $write("   (host predicted 14 14 30 14 14 30)\n");
    $finish;
  end
endmodule
