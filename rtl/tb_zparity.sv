`timescale 1ns/1ps
module tb_zparity;
  `include "zparity_vectors.vh"
  logic [4:0] phase [0:3];
  logic [3:0] sgn, bnd; logic ok;
  zparity dut (.phase(phase), .sgn(sgn), .boundary(bnd), .anomaly_ok(ok));
  int smis=0, bcnt=0, okbad=0, antibad=0, sumY=0, sumY3=0;
  initial begin
    for (int t=0;t<NPH;t++) begin
      for (int c=0;c<4;c++) phase[c]=t[4:0];
      #1;
      if (sgn !== ESGN[t]) smis++;
      if (!ANTI[t]) antibad++;              // oracle: C^15 = -q at every phase
      if (!ok) okbad++;
      for (int c=0;c<4;c++) begin
        sumY  += sgn[c] ? -1 : 1;
        sumY3 += sgn[c] ? -1 : 1;           // Y=+-1 so Y^3 == Y
        if (bnd[c]) bcnt++;
      end
    end
    $display("ZP_SIGN     sign mismatches=%0d", smis);
    $display("ZP_ANTI     phases where C^15 is NOT the antipode=%0d (must be 0)", antibad);
    $display("ZP_SUM      SUM Y=%0d  SUM Y^3=%0d (both must be 0)", sumY, sumY3);
    $display("ZP_BOUND    boundary assertions=%0d (must be 8: 2 per clock)", bcnt);
    $display("ZP_OK       anomaly_ok low on %0d phases (must be 0)", okbad);
    $finish;
  end
endmodule
