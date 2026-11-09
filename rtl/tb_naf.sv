`timescale 1ns/1ps
module tb_naf;
  localparam int W=28, S=24, M=9;
  `include "zharm3_vectors.vh"
  logic signed [W-1:0] cm [0:M];
  logic signed [W-1:0] ya, yb;
  zharm3  #(.W(W),.S(S)) ref_bin (.cm(cm), .inv3(ya));
  zharm3n #(.W(W),.S(S)) dut_naf (.cm(cm), .inv3(yb));
  int n=0, mis=0, vmis=0;
  initial begin
    for (int i=0;i<NV;i++) begin
      for (int m=0;m<=M;m++) cm[m]=VC[i][m];
      #1; n++;
      if (ya !== yb) begin
        mis++;
        if (mis<4) $display("NAF MISMATCH i=%0d binary=%0d naf=%0d", i, ya, yb);
      end
      if (yb !== VO[i]) vmis++;        // and against the host oracle directly
    end
    $display("NAF_VS_BIN  n=%0d mismatches=%0d (must be 0: same math)", n, mis);
    $display("NAF_VS_HOST n=%0d mismatches=%0d (must be 0)", n, vmis);
    $finish;
  end
endmodule
