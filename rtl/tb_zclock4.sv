`timescale 1ns/1ps
module tb_zclock4;
  `include "zclock4_vectors.vh"
  logic clk=0, rst=1; logic [3:0] adv=4'hF;
  logic signed [2:0] q [0:3][0:7];
  logic [4:0] phase [0:3];
  logic [3:0] shell [0:5];
  logic exfail;
  always #5 clk=~clk;
  zclock4 dut (.clk(clk),.rst(rst),.adv(adv),.q(q),.phase(phase),.shell(shell),
               .exact_fail(exfail));
  logic signed [2:0] seed [0:3][0:7];
  int smis=0, pmis=0, rmis=0;
  initial begin
    repeat(2) @(negedge clk); rst=0; @(negedge clk);
    for (int c=0;c<4;c++) for (int i=0;i<8;i++) seed[c][i]=q[c][i];
    for (int t=0;t<NTK;t++) begin
      for (int n=0;n<6;n++)
        if (shell[n] !== ESH[t][n]) begin
          smis++;
          if (smis<4) $display("SHELL MISMATCH t=%0d pair=%0d got=%0d exp=%0d",
                               t,n,shell[n],ESH[t][n]);
        end
      // ⛔ phase is sampled AFTER the edge that advanced it, so at TB step t the
      //    counter already reads t+1 mod 30. Comparing against t failed on all
      //    120 samples (4 clocks x 30 ticks) -- uniformly, which is the signature
      //    of an off-by-one, not drift. Compare against the advanced value.
      for (int c=0;c<4;c++) if (phase[c] !== ((t+1) % 30)) pmis++;
      @(negedge clk);
    end
    // ⛔ CLOSURE: after 30 ticks every clock must be EXACTLY back at its seed
    for (int c=0;c<4;c++) for (int i=0;i<8;i++) if (q[c][i] !== seed[c][i]) rmis++;
    $display("ZC4_SHELL  ticks=%0d shell_mismatches=%0d", NTK, smis);
    $display("ZC4_PHASE  phase_mismatches=%0d", pmis);
    $display("ZC4_CLOSE  limbs_not_back_at_seed_after_30=%0d (must be 0)", rmis);
    $display("ZC4_EXACT  exact_fail=%0b (must be 0)", exfail);
    $finish;
  end
endmodule
