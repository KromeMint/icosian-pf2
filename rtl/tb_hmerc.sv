`timescale 1ns/1ps
module tb_hmerc;
  localparam int W=28, S=24, M=9;
  `include "zharm3_merc.vh"
  logic signed [W-1:0] cm [0:M];
  logic signed [W-1:0] y;
  zharm3 #(.W(W),.S(S)) dut (.cm(cm), .inv3(y));
  integer err, maxerr=0; integer tot=0;
  initial begin
    for (int i=0;i<NR;i++) begin
      for (int m=0;m<=M;m++) cm[m]=CM[i][m];
      #1;
      err = (y > TR[i][27:0]) ? (y - TR[i][27:0]) : (TR[i][27:0] - y);
      if (err > maxerr) maxerr = err;
      tot = tot + err;
      if (i<4) $display("MERC[%0d] rtl=%0d true=%0d err=%0d", i, y, TR[i][27:0], err);
    end
    $display("HM_N       samples=%0d", NR);
    $display("HM_MAXERR  max abs err = %0d LSB of 2^-24", maxerr);
    $display("HM_MEAN    mean abs err = %0d LSB", tot/NR);
    $finish;
  end
endmodule
