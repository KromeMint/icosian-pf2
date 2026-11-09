`timescale 1ns/1ps
module tb_zmanip;
  localparam int W=20, NC=30;
  `include "zclock4_vectors.vh"
  `include "zband_vectors.vh"
  logic clk=0, rst=1;
  logic [3:0] adv=4'hF; logic [1:0] rop=2'd0;
  logic signed [W-1:0] sa=20'sd1, sb=20'sd0;
  logic signed [21:0] xin=22'sd0;
  logic signed [2:0] q [0:3][0:7];
  logic [4:0] phase [0:3];
  logic [3:0] shell [0:5], at_band, sgn, bnd, rovf;
  logic rv, exf, aok; logic [2:0] nb;
  logic signed [W-1:0] ra, rb; logic [5:0] rlen;
  logic signed [21:0] inv3;
  always #5 clk=~clk;
  zmanip_top #(.W(W),.NC(NC)) dut (.clk(clk),.rst(rst),.adv(adv),.rop(rop),
    .seed_a(sa),.seed_b(sb),.xin(xin),.q(q),.phase(phase),.shell(shell),
    .at_band(at_band),.rendezvous(rv),.n_at_band(nb),.sgn(sgn),.boundary(bnd),
    .r_a(ra),.r_b(rb),.r_len(rlen),.inv3(inv3),.exact_fail(exf),.r_ovf(rovf),
    .anomaly_ok(aok));
  logic signed [2:0] seed [0:3][0:7];
  int smis=0, bmis=0, pmis=0, rmis=0, bcnt=0, sumY=0, radmis=0;
  initial begin
    repeat(3) @(negedge clk); rst=0; @(negedge clk);
    for (int c=0;c<4;c++) for (int i=0;i<8;i++) seed[c][i]=q[c][i];
    // ⛔ HOLD THE CLOCKS DURING THE RADIUS SEED. The first cut left adv=4'hF through
    //    the seed cycle, so the clocks took an extra tick and ran one ahead of the loop
    //    index -- phase off by exactly 120 (4x30, uniform = off-by-one, not drift), and
    //    band/closure both reading 26. ONE TB bug, three failing gates.
    adv=4'h0; rop=2'd1; @(negedge clk); rop=2'd2; adv=4'hF;
    for (int t=0;t<30;t++) begin
      for (int n=0;n<6;n++) if (shell[n] !== ESH[(t+1)%30][n]) smis++;
      // ⛔ SAMPLED AFTER THE EDGE: phase and everything derived from it read t+1.
      //    I fixed this in tb_zclock4 and did not carry it here -- 120 phase mismatches
      //    (4x30, uniform) and 22 band mismatches, one cause.
      if (nb !== ENB[(t+1)%30]) bmis++;
      for (int c=0;c<4;c++) begin
        if (phase[c] !== ((t+1)%30)) pmis++;
        sumY += sgn[c] ? -1 : 1;
        if (bnd[c]) bcnt++;
      end
      @(negedge clk);
    end
    for (int c=0;c<4;c++) for (int i=0;i<8;i++) if (q[c][i]!==seed[c][i]) rmis++;
    $display("MT_SHELL    cross-clock shell mismatches=%0d", smis);
    $display("MT_BAND     equator count mismatches=%0d", bmis);
    $display("MT_PHASE    phase mismatches=%0d", pmis);
    $display("MT_CLOSE    clocks not back at seed after 30=%0d", rmis);
    $display("MT_PARITY   SUM Y over the revolution=%0d (must be 0)", sumY);
    $display("MT_BOUND    half-period boundaries hit=%0d (must be 8)", bcnt);
    $display("MT_EXACT    exact_fail=%0b  anomaly_ok=%0b  r_ovf=%b", exf, aok, rovf);
    $display("MT_RADIUS   phi-ladder len=%0d head=(%0d,%0d)", rlen, ra, rb);
    $finish;
  end
endmodule
