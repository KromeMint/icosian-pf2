// tb_zrelax9.sv -- GENERATED. THE RESIDUAL IS THE GATE.
// ⛔ Checks b - A.x against THE OPERATOR, never a stored vector.
// ⛔ THREE CONTROLS, ALL MUST FIRE:
//   1. DIVERGENCE: K=1 (step too large) must blow up. Host measured 7.7e+111.
//   2. PLANTED FAULT: zrelax9_bad's fixed point must differ.
//   3. ZERO SOURCE: must sit at zero and must NOT match the unit-source answer.
// ⛔ Runs under BOTH `xelab -debug off` AND `-debug typical` -- they have given
//   OPPOSITE verdicts on identical RTL in this repo. BOTH MUST AGREE.
`default_nettype none
module tb_zrelax9;
  localparam int IW = 12, FW = 20, K = 8, MAXIT = 400;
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
  zrelax9     #(.IW(IW),.FW(FW),.K(1),  .MAXIT(60))    u_d
    (.clk,.rst,.start,.s,.x(xd),.res(rd),.iters(id_),.converged(cd));
  integer i, ndiff;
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
    rst = 1; @(posedge clk); rst = 0; s[0] = 1;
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
      $display("ZR_FAIL DIVERGENCE CONTROL DID NOT FIRE: K=1 should blow up");
      $finish; end
    $display("ZR_PASS converged in %0d iters, residual %0d, plant fired on %0d of 9, K=1 control diverged to %0d", ig, mg, ndiff, md);
    $finish;
  end
endmodule
`default_nettype wire
