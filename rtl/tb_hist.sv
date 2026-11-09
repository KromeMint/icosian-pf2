`timescale 1ns/1ps
module tb_hist;
  localparam int W=22, S=20;
  `include "zcasc3_hist.vh"
  logic signed [W-1:0] x, y;
  zcasc3 #(.W(W),.S(S)) dut (.x(x), .inv3(y));
  integer err, maxerr=0, sumabs=0;
  initial begin
    for (int i=0;i<NH;i++) begin
      x = XH[i]; #1;
      err = (y > YH[i]) ? (y - YH[i]) : (YH[i] - y);
      if (err > maxerr) maxerr = err;
      sumabs = sumabs + err;
      if (i < 5)
        $display("HIST[%0d] x=%0d  rtl=%0d  true=%0d  err=%0d", i, XH[i], y, YH[i], err);
    end
    $display("HIST_N      samples=%0d", NH);
    $display("HIST_MAXERR max abs error = %0d LSB of 2^-20", maxerr);
    $display("HIST_MEAN   mean abs error = %0d LSB", sumabs/NH);
    $finish;
  end
endmodule
