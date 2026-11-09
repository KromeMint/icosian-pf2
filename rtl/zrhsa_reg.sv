// zrhsa_reg.sv -- REGISTERED WRAPPER so zrhsa's combinational path can be TIMED.
//
// ⛔ zrhsa is purely combinational, so a timing report on it alone has no start and no
//   end point and would read "no paths". Registers on every input and output make the
//   longest path measurable. The wrapper's own registers are counted in the FF total and
//   are NOT part of the datapath -- stated so the number is attributable.
//
// ⛔⛔ AND DO NOT QUOTE A POST-SYNTH fmax AS IF IT WERE REAL. M51: "WNS +0.797 ns at
//   2.000 ns and NO fmax quoted -- this project's synth->route derate is 2.49x." The
//   honest output is WNS at a STATED period, plus the derate, plus the endpoints.
`default_nettype none
module zrhsa_reg #(parameter int W = 24, parameter int WW = 26,
                   parameter int WR1 = 26, parameter int WU = 26) (
    input  var logic clk,
    input  var logic signed [W-1:0]   dr_i [0:2],
    input  var logic signed [WW-1:0]  w_i  [0:2],
    input  var logic signed [WR1-1:0] r1_i,
    output var logic signed [55:0]    acc_o [0:2]
);
  logic signed [W-1:0]   dr_r [0:2];
  logic signed [WW-1:0]  w_r  [0:2];
  logic signed [WR1-1:0] r1_r;
  wire  signed [55:0]    acc_c [0:2];
  wire  signed [WU-1:0]  u_c   [0:2];
  logic signed [55:0]    acc_r [0:2];

  always_ff @(posedge clk) begin
    for (int i = 0; i < 3; i++) begin
      dr_r[i] <= dr_i[i];
      w_r[i]  <= w_i[i];
      acc_r[i] <= acc_c[i];
    end
    r1_r <= r1_i;
  end

  zrhsa #(.W(W),.WW(WW),.WR1(WR1),.WU(WU)) u_dut
    (.dr(dr_r), .w(w_r), .r1(r1_r), .acc(acc_c), .u(u_c));

  always_comb for (int i = 0; i < 3; i++) acc_o[i] = acc_r[i];
endmodule
`default_nettype wire
