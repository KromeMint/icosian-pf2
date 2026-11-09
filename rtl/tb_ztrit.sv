`timescale 1ns/1ps
module tb_ztrit;
  logic [4:0] phase [0:3];
  logic [3:0] p, m, bal; logic signed [1:0] al [0:3]; logic flt;
  ztrit dut (.phase(phase), .p(p), .m(m), .balance(bal), .alimb(al), .fault(flt));
  int nup=0, ndn=0, nbal=0, nflt=0, swapbad=0, sumtrit=0;
  logic [3:0] pA[0:29], mA[0:29];
  initial begin
    for (int t=0;t<30;t++) begin
      for (int c=0;c<4;c++) phase[c]=t[4:0];
      #1;
      pA[t]=p; mA[t]=m;
      for (int c=0;c<4;c++) begin
        if (p[c]) nup++;
        if (m[c]) ndn++;
        if (bal[c]) nbal++;
        sumtrit += al[c];
      end
      if (flt) nflt++;
    end
    // ⛔ C^15 must be the p<->m SWAP, at every phase
    for (int t=0;t<30;t++)
      if (pA[t] !== mA[(t+15)%30] || mA[t] !== pA[(t+15)%30]) swapbad++;
    $display("ZT_CENSUS  above=%0d balance=%0d below=%0d (want 45/30/45)", nup, nbal, ndn);
    $display("ZT_FAULT   impossible (p&m) asserted on %0d phases (must be 0)", nflt);
    $display("ZT_SWAP    phases where C^15 is NOT the p<->m swap=%0d (must be 0)", swapbad);
    $display("ZT_SUM     sum of the trit over a revolution=%0d (must be 0)", sumtrit);
    $finish;
  end
endmodule
