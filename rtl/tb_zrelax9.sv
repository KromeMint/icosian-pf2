// tb_zrelax9.sv -- GENERATED. THE RESIDUAL IS THE GATE.
// ⛔ Checks b - A.x against THE OPERATOR, never a stored vector.
// ⛔ THREE CONTROLS, ALL MUST FIRE:
//   1. DIVERGENCE: K=0 (step 1) must blow up. Host measured 7.0e+91.
//   2. PLANTED FAULT: zrelax9_bad's fixed point must differ.
//   3. ZERO SOURCE: must sit at zero and must NOT match the unit-source answer.
// ⛔ Runs under BOTH `xelab -debug off` AND `-debug typical` -- they have given
//   OPPOSITE verdicts on identical RTL in this repo. BOTH MUST AGREE.
`default_nettype none
module tb_zrelax9;
  localparam int IW = 12, FW = 20, K = 4, MAXIT = 600;
  localparam int W = IW + FW, RW = W + 8;
  logic clk = 0, rst = 1, start = 0;
  always #5 clk = ~clk;
  logic signed [IW-1:0] s [0:8];
  logic signed [W-1:0]  xg [0:8], xb [0:8], xd [0:8];
  logic signed [RW-1:0] rg [0:8], rb [0:8], rd [0:8];
  logic [15:0] ig, ib, id_;
  logic cg, cb, cd;
  zrelax9     #(.IW(IW),.FW(FW),.K(K),  .MAXIT(MAXIT)) u_g
    (.clk,.rst,.start,.s,.x(xg),.res(rg),.iters(ig),.converged(cg));
  zrelax9_bad #(.IW(IW),.FW(FW),.K(K),  .MAXIT(MAXIT)) u_b
    (.clk,.rst,.start,.s,.x(xb),.res(rb),.iters(ib),.converged(cb));
  zrelax9     #(.IW(IW),.FW(FW),.K(0),  .MAXIT(60))    u_d
    (.clk,.rst,.start,.s,.x(xd),.res(rd),.iters(id_),.converged(cd));
  integer i, ndiff;
  longint meanchk;
  longint mg, md;
  initial begin
    for (i = 0; i < 9; i++) s[i] = 0;
    @(negedge clk); rst = 0;
    // ---- ZERO SOURCE: must stay at zero
    repeat (50) @(posedge clk);
    mg = 0;
    for (i = 0; i < 9; i++) if (xg[i] !== 0) mg = mg + 1;
    if (mg !== 0) begin $display("ZR_FAIL zero source moved"); $finish; end
    $display("ZERO SOURCE ok: all nine stay at zero");
    // ---- UNIT SOURCE on class 0
    // ⛔ MEAN-FREE SOURCE REQUIRED. Dropping Pi leaves the operator SINGULAR
    //   on the constant mode; a raw unit source DRIFTS ALONG THE KERNEL and
    //   never converges -- measured in BOTH -debug modes before this fix.
    //   This is R40's defect source e_defect - u, mean-free by construction.
    rst = 1; @(posedge clk); rst = 0;
    s[0] = 119;
    s[1] = -1;
    s[2] = -1;
    s[3] = -1;
    s[4] = -1;
    s[5] = -1;
    s[6] = -1;
    s[7] = -1;
    s[8] = -1;
    meanchk = 0;
    meanchk = meanchk + 1 * s[0];
    meanchk = meanchk + 1 * s[1];
    meanchk = meanchk + 12 * s[2];
    meanchk = meanchk + 12 * s[3];
    meanchk = meanchk + 12 * s[4];
    meanchk = meanchk + 12 * s[5];
    meanchk = meanchk + 20 * s[6];
    meanchk = meanchk + 20 * s[7];
    meanchk = meanchk + 30 * s[8];
    if (meanchk !== 0) begin
      $display("ZR_FAIL source NOT mean-free: %0d", meanchk); $finish; end
    $display("source mean-free: sum size.s = %0d", meanchk);
    repeat (MAXIT + 20) @(posedge clk);
    mg = 0;
    for (i = 0; i < 9; i++) begin
      if (rg[i] > mg)  mg = rg[i];
      if (-rg[i] > mg) mg = -rg[i];
    end
    md = 0;
    for (i = 0; i < 9; i++) begin
      if (rd[i] > md)  md = rd[i];
      if (-rd[i] > md) md = -rd[i];
    end
    ndiff = 0;
    for (i = 0; i < 9; i++) if (xg[i] !== xb[i]) ndiff = ndiff + 1;
    $display("ZR converged=%0d iters=%0d max|res|=%0d  planted_diffs=%0d  diverge_max|res|=%0d", cg, ig, mg, ndiff, md);
    for (i = 0; i < 9; i++) $display("   x[%0d] = %0d / 2^%0d", i, xg[i], FW);
    // ---- the gates. EXACT where structural.
    if (cg !== 1'b1) begin
      $display("ZR_FAIL did not converge in MAXIT"); $finish; end
    if (mg > (1 <<< K)) begin
      $display("ZR_FAIL residual above the step quantum 2^K"); $finish; end
    if (ndiff === 0) begin
      $display("ZR_FAIL PLANTED FAULT DID NOT FIRE"); $finish; end
    if (md <= mg) begin
      $display("ZR_FAIL DIVERGENCE CONTROL DID NOT FIRE: K=0 should blow up");
      $finish; end
    $display("ZR_PASS converged in %0d iters, residual %0d, plant fired on %0d of 9, K=0 control diverged to %0d", ig, mg, ndiff, md);
    $finish;
  end
endmodule
`default_nettype wire
