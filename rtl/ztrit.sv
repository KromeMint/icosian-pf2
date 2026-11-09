// ztrit.sv -- GENERATED. THE PHI STATE-SIGN, AS TWO BINARY SIGNS.
//
//   THE STATE IS TERNARY, NOT BINARY. zparity.sv reports phase[4] -- which half of
//   the double cover -- and that is a real quantity but it CANNOT EXPRESS BALANCE.
//   The sign state is {phi-1, phi, phi+1} = {(-1,1), (0,1), (1,1)}: ONE limb pair
//   differing only in the a-limb, so the TRIT *IS* the a-limb and rides in the
//   integer lane while phi carries the state.
//
//   ⚑ WHY phi AND NOT 0 FOR BALANCE: in a plain trit, 0 is an ABSENCE that multiplies
//     everything to nothing. Here balance is phi -- a UNIT (N = -1), exactly
//     invertible in integers. 'There is no 0 in this machine; 0 defines a state of
//     BALANCE.' That order is arithmetic here, not a convention.
//   MEASURED on the limbs: (phi-1)(phi+1) = phi EXACTLY -- outer x outer = middle,
//   and NO other pair of the three does it. (phi-1)+(phi+1) = 2.phi, evenly spaced.
//   Norms: N(phi-1) = -1, N(phi) = -1, N(phi+1) = +1 -- units, no division anywhere.
//
//   ⚑ AND EACH TERNARY STATE IS TWO BINARY SIGNS -- the UP and DOWN plates:
//        p=1 m=0  ->  phi+1   above the seam
//        p=0 m=1  ->  phi-1   below the seam
//        p=0 m=0  ->  phi     ON the seam, BALANCE
//        p=1 m=1  ->  IMPOSSIBLE. `fault` asserts; it can never occur on the carrier.
//     Negation is a SWAP of p and m -- one wire -- so C^15 = -q is free in this form.
//
//   CENSUS over 4 clocks x 30 phases: 45 above, 30 BALANCE, 45 below. The 30 balance
//   phases ARE the seam, the same 4+6+6+14 the band scheduler walks.
//   t vs t+15 is ANTI-equal 15/15 on every clock (C^15 flips the sign state), and the
//   BALANCE states map to themselves -- balance is self-conjugate.
`default_nettype none
module ztrit (
    input  var logic [4:0] phase [0:3],
    output var logic [3:0] p,            // above the seam
    output var logic [3:0] m,            // below the seam
    output var logic [3:0] balance,      // on the seam -- the phi state
    output var logic signed [1:0] alimb [0:3],  // the trit: -1 / 0 / +1
    output var logic       fault         // p & m -- must NEVER assert
);
  localparam logic [29:0] PU0 = 30'b101001010100101010010101001010;
  localparam logic [29:0] MD0 = 30'b010010101001010101001010100101;
  localparam logic [29:0] PU1 = 30'b100101010010101000010101001010;
  localparam logic [29:0] MD1 = 30'b000010101001010100101010010101;
  localparam logic [29:0] PU2 = 30'b100001010110101000010101001010;
  localparam logic [29:0] MD2 = 30'b000010101001010100001010110101;
  localparam logic [29:0] PU3 = 30'b010001000010001000010001001010;
  localparam logic [29:0] MD3 = 30'b000010001001010010001000010001;
  always_comb begin
    p[0] = PU0[phase[0]];  m[0] = MD0[phase[0]];
    p[1] = PU1[phase[1]];  m[1] = MD1[phase[1]];
    p[2] = PU2[phase[2]];  m[2] = MD2[phase[2]];
    p[3] = PU3[phase[3]];  m[3] = MD3[phase[3]];
    for (int c=0;c<4;c++) begin
      balance[c] = ~p[c] & ~m[c];
      alimb[c]   = p[c] ? 2'sd1 : (m[c] ? -2'sd1 : 2'sd0);
    end
    fault = |(p & m);
  end
endmodule
`default_nettype wire
