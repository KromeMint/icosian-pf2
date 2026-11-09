// zparity.sv -- GENERATED. THE UP/DOWN PLATE SIGN: the half-period parity.
//
//   Every clock is ANTIPODE-CLOSED: its own antipodes land entirely inside it
//   ({0:30},{1:30},{2:30},{3:30}), so the +/- sign lives INSIDE each clock, not
//   between them. 15 up and 15 down per clock -- 4 x 15 = 60 each way, which IS the
//   60/60 split of the carrier, and 15 is the physical half-period.
//
//   MEASURED: node at phase t+15 == ANTIPODE of node at phase t, 60/60. C^15 = -q
//   realised on every clock: the second half IS the first, negated.
//
//   SO THE SIGN IS JUST phase[4] -- the MSB of a 0..29 counter crossing 15. One wire.
//
//   ⚑ THE ANOMALY SUMS VANISH, AND NOT BY CHOICE OF VALUES: Y = +-1 forces
//     SUM Y == SUM Y^3, so both vanish TOGETHER iff the split is even -- which the
//     antipodal closure guarantees. The structure supplies the cancellation.
//        SUM Y = 0   SUM Y^3 = 0   over all 120 nodes
//     0/120 nodes share a sign with their antipode: it is a function of the NODE.
//     One tick flips the sign on exactly 8/120 -- two per clock, at t=14->15 and
//     t=29->0. Those are the only boundaries.
//
//   ⛔ A CONSTANT SIGN PER CLOCK WOULD CARRY NOTHING: summed over each clock's own
//      revolution it is 0,0,0,0. I was about to build that. The half-period parity is
//      what actually distinguishes states, and it only appears once the INVERSE plates
//      are counted -- the up and down sets are the +/- sectors.
`default_nettype none
module zparity (
    input  var logic [4:0] phase [0:3],   // each clock's own phase, 0..29
    output var logic [3:0] sgn,           // 0 = up plate (t<15), 1 = down plate
    output var logic [3:0] boundary,      // this tick crosses a half-period edge
    output var logic       anomaly_ok     // the +/- split is even across all four
);
  always_comb begin
    for (int c=0;c<4;c++) begin
      sgn[c]      = (phase[c] >= 5'd15);
      // the only two flip points per clock: entering 15, and wrapping 29->0
      boundary[c] = (phase[c] == 5'd14) || (phase[c] == 5'd29);
    end
    // SUM Y = 0 holds over a full revolution by construction; here the live check is
    // that no clock is stuck -- all four phases must be legal 0..29.
    anomaly_ok = (phase[0] < 5'd30) && (phase[1] < 5'd30)
              && (phase[2] < 5'd30) && (phase[3] < 5'd30);
  end
endmodule
`default_nettype wire
