`timescale 1ns/1ps
module tb_zband;
  `include "zband_vectors.vh"
  logic [4:0] phase [0:3];
  logic [3:0] at_band; logic rv; logic [2:0] n;
  zband dut (.phase(phase), .at_band(at_band), .rendezvous(rv), .n_at_band(n));
  int nmis=0, amis=0, rmis=0, p15=0;
  logic [2:0] seen [0:29];
  initial begin
    for (int t=0;t<NP2;t++) begin
      for (int c=0;c<4;c++) phase[c]=t[4:0];   // LOCKSTEP
      #1;
      if (n !== ENB[t]) begin
        nmis++;
        if (nmis<3) $display("N MISMATCH t=%0d got=%0d exp=%0d", t, n, ENB[t]);
      end
      if (at_band !== EAT[t]) amis++;
      if (rv !== (ENB[t] > 3'd1)) rmis++;
      seen[t] = n;
    end
    // ⛔ THE PHYSICAL-PERIOD CHECK: a physical observable must repeat at 15, not 30.
    for (int t=0;t<15;t++) if (seen[t] !== seen[t+15]) p15++;
    $display("ZB_COUNT  n_at_band mismatches=%0d  at_band mismatches=%0d", nmis, amis);
    $display("ZB_RV     rendezvous mismatches=%0d", rmis);
    $display("ZB_P15    phases where t and t+15 DIFFER=%0d (must be 0: period is 15)", p15);
    $finish;
  end
endmodule
