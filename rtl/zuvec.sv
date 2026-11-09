// zuvec.sv -- u = rho^-1 * w, the piece ROUTE A needs and M108 did not build.
// ⛔ Widths from ranges: |w| <= 1+e, |rho^-1| <= 1/(1-e), |u| <= 1. Three runtime
//    multiplies. This is what route A's 7,726 LUT EXCLUDED, so quoting that figure
//    against route B's 15,920 was comparing a part to a whole.
`default_nettype none
module zuvec #(parameter int W = 24, parameter int WW = 26, parameter int WR1 = 26) (
    input  var logic signed [WW-1:0]  w  [0:2],
    input  var logic signed [WR1-1:0] r1,
    output var logic signed [W:0]     u  [0:2]
);
  localparam int MX = WW + WR1 + 4;
  logic signed [MX-1:0] wx [0:2], r1x, p [0:2];
  always_comb begin
    r1x = r1;
    for (int i = 0; i < 3; i++) begin
      wx[i] = w[i];
      p[i]  = wx[i] * r1x;
      u[i]  = p[i] >>> W;
    end
  end
endmodule
`default_nettype wire
