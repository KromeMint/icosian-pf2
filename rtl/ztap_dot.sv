// ztap_dot.sv -- THE TAP. zdot reads the tick tree's existing limb state.
//
// ⚑ NO DECODE, NO TABLE, NO NEW ARITHMETIC. ztick8 already carries the carrier element
//   as 8 limbs x 3 bits (measured range [-2,2]), which IS zdot's input format. The only
//   difference is ORDERING:
//        ztick8 : v[0:7] INTERLEAVED  [a0,b0,a1,b1,a2,b2,a3,b3]
//        zdot   : q1a[0:3], q1b[0:3]  SPLIT
//   so the tap is a wire permutation: qa[i] = v[2i], qb[i] = v[2i+1]. Zero logic.
//
// ⛔ ORDERING IS THE THING THAT FAILS SILENTLY. Both conventions are 8 signed 3-bit
//   values; a wrong map still elaborates, still synthesises, and returns plausible
//   numbers. This module is verified against the host oracle on real carrier pairs,
//   not assumed.
`default_nettype none

module ztap_dot (
    input  var logic signed [2:0] v1 [0:7],   // body 1, tick-tree limb order
    input  var logic signed [2:0] v2 [0:7],   // body 2
    output var logic signed [3:0] ca, cb,     // <q1,q2> as a Z[phi] pair
    output var logic [3:0]        shell       // one of the nine, 15 = OFF LATTICE
);
  logic signed [2:0] q1a [0:3], q1b [0:3], q2a [0:3], q2b [0:3];
  always_comb for (int i = 0; i < 4; i++) begin
    q1a[i] = v1[2*i];  q1b[i] = v1[2*i+1];
    q2a[i] = v2[2*i];  q2b[i] = v2[2*i+1];
  end
  zdot u_dot (.q1a(q1a), .q1b(q1b), .q2a(q2a), .q2b(q2b),
              .ca(ca), .cb(cb), .shell(shell));
endmodule
`default_nettype wire
