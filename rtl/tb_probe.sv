`timescale 1ns/1ps
module tb_probe;
  localparam int W=24, WU=18;
  logic signed [W-1:0] dr[0:2]; logic signed [WU:0] u[0:2]; logic signed [W-1:0] rinv;
  wire signed [51:0] acc[0:2], prin[0:2], psh[0:2]; wire signed [W+2:0] br[0:2];
  wire signed [W-1:0] kmu;
  zrhs_probe #(.W(W),.WU(WU)) d(.dr(dr),.u(u),.rinv(rinv),.acc(acc),.o_br(br),
    .o_prin(prin),.o_pshift(psh),.o_kmu(kmu));
  initial begin
    dr[0]=24'sd182615; dr[1]=24'sd127252; dr[2]=-24'sd70931;
    u[0]=-19'sd245220; u[1]=-19'sd7899; u[2]=19'sd92327; rinv=24'sd13490247; #1;
    $display("PROBE KMU     = %0d", kmu);
    $display("PROBE br      = %0d %0d %0d", br[0],br[1],br[2]);
    $display("PROBE p_rin   = %0d %0d %0d", prin[0],prin[1],prin[2]);
    $display("PROBE p_rin>>W= %0d %0d %0d", psh[0],psh[1],psh[2]);
    $display("PROBE acc     = %0d %0d %0d", acc[0],acc[1],acc[2]);
    $finish; end
endmodule
