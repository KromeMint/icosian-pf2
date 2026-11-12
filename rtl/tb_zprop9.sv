// tb_zprop9.sv -- GENERATED. THE RATE IS THE GATE.
// ⛔ The corpus states the relaxation rate is phi/2. Host measured 0.809016982
//   against phi/2 = 0.809016994. NO EARLIER BENCH HERE MEASURED A RATE.
// ⛔ Runs under BOTH -debug modes; they have disagreed on identical RTL here.
`default_nettype none
module tb_zprop9;
  localparam int IW = 12, FW = 20, W = IW + FW;
  logic clk = 0, rst = 1, start = 0;
  always #5 clk = ~clk;
  logic signed [IW-1:0] s [0:8];
  logic signed [W-1:0] xg [0:8], dg [0:8], xb [0:8], db [0:8];
  logic [15:0] tg, tb_;
  zprop9     #(.IW(IW),.FW(FW)) u_g (.clk,.rst,.start,.s,.x(xg),.dlt(dg),.tick(tg));
  zprop9_bad #(.IW(IW),.FW(FW)) u_b (.clk,.rst,.start,.s,.x(xb),.dlt(db),.tick(tb_));
  integer i, ndiff;
  longint meanchk, m1, m2, nz;
  initial begin
    for (i = 0; i < 9; i++) s[i] = 0;
    @(negedge clk); rst = 0;
    repeat (40) @(posedge clk);
    nz = 0;
    for (i = 0; i < 9; i++) if (xg[i] !== 0) nz = nz + 1;
    if (nz !== 0) begin $display("ZP_FAIL zero source moved"); $finish; end
    $display("ZERO SOURCE ok");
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
      $display("ZP_FAIL source NOT mean-free: %0d", meanchk); $finish; end
    $display("source mean-free: sum size.s = %0d", meanchk);
    // let it relax, then measure the DELTA RATIO over ten ticks
    repeat (30) @(posedge clk);
    m1 = 0;
    for (i = 0; i < 9; i++) begin
      if (dg[i] > m1)  m1 = dg[i];
      if (-dg[i] > m1) m1 = -dg[i];
    end
    repeat (10) @(posedge clk);
    m2 = 0;
    for (i = 0; i < 9; i++) begin
      if (dg[i] > m2)  m2 = dg[i];
      if (-dg[i] > m2) m2 = -dg[i];
    end
    ndiff = 0;
    for (i = 0; i < 9; i++) if (xg[i] !== xb[i]) ndiff = ndiff + 1;
    $display("ZP tick=%0d  |delta| %0d -> %0d over 10 ticks  planted_diffs=%0d", tg, m1, m2, ndiff);
    for (i = 0; i < 9; i++) $display("   x[%0d] = %0d / 2^%0d", i, xg[i], FW);
    // phi/2 ^ 10 = 0.1206... so m2 should be near m1 * 0.1206
    if (m1 <= 0) begin $display("ZP_FAIL no motion"); $finish; end
    if (m2 >= m1) begin $display("ZP_FAIL not contracting"); $finish; end
    if (m2 * 100 > m1 * 20) begin
      $display("ZP_FAIL decay too slow for phi/2 over 10 ticks"); $finish; end
    if (m2 * 100 < m1 * 6) begin
      $display("ZP_FAIL decay too fast for phi/2 over 10 ticks"); $finish; end
    if (ndiff === 0) begin
      $display("ZP_FAIL PLANTED FAULT DID NOT FIRE"); $finish; end
    $display("ZP_PASS rate band ok (%0d -> %0d), plant fired on %0d of 9", m1, m2, ndiff);
    $finish;
  end
endmodule
`default_nettype wire
