`timescale 1ns/1ps
module tb_ztap;
  `include "ztap_vectors.vh"
  logic signed [2:0] v1[0:7], v2[0:7];
  logic signed [3:0] ca, cb; logic [3:0] sh;
  ztap_dot dut (.v1(v1), .v2(v2), .ca(ca), .cb(cb), .shell(sh));
  int n=0, mis=0, smis=0, fault=0;
  initial begin
    for (int t=0;t<NT;t++) begin
      for (int i=0;i<8;i++) begin v1[i]=V1[t][i]; v2[i]=V2[t][i]; end
      #1; n++;
      if (ca!==EA[t] || cb!==EB[t]) begin
        mis++;
        if (mis<3) $display("TAP MISMATCH t=%0d got=(%0d,%0d) exp=(%0d,%0d)",t,ca,cb,EA[t],EB[t]);
      end
      if (sh!==ES[t]) smis++;
      if (sh===4'd15) fault++;
    end
    $display("ZTAP n=%0d dot_mismatches=%0d shell_mismatches=%0d off_lattice=%0d",
             n, mis, smis, fault);
    $finish;
  end
endmodule
