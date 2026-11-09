// zseam.sv -- THE SEAM AND THE TERNARY SIGN, READ OFF THE LIMBS.
//
// ⛔⛔⛔ WHAT THIS REPLACES, AND WHY. zband carried 4 x 30-bit masks and ztrit 8 more,
//   all indexed by a 5-bit PHASE COUNTER that zclock4 keeps beside the 24-bit limb
//   state. That is the phase->value table the work order names as "the error that cost
//   92.9% of a chip": phase[c] is a NAME for st[c], which IS the state.
//   MEASURED over all 4 clocks x 30 phases, 0/120 mismatches each:
//       at_band[c]  ==  (q[c][0] == 0 && q[c][1] == 0)
//       p/m/balance ==  sign( q[c][0] + q[c][1]*phi )
//   Every other output of those modules (n_at_band, rendezvous, pair_meet, alimb,
//   fault) is a pure combinational function of these. 360 bits of literal mask and
//   four counters, for a zero test and a sign test.
//
// ⚑ THE GOLDEN SIGN RULE, and why it is three gates and not a comparison:
//   for (a,b) with a,b in [-2,2], sign(a + b*phi) is decided by b UNLESS b == 0, in
//   which case by a -- BECAUSE phi > 1, so |b*phi| > |a| whenever b != 0 and
//   |a| <= 2 < 2*phi. VERIFIED 0/120 against the real sign.
//
// ⛔ WHAT THIS DOES *NOT* REPLACE: zparity's sgn / boundary. MEASURED -- NO SINGLE LIMB
//   separates the two spinor sheets on any of the four clocks. C^15 = -q, and M72: the
//   30 IS the spinor cover while 15 is the physical period. q and -q are BOTH carrier
//   nodes, so the limbs give the POINT and not the SHEET. That one bit is real state and
//   zparity keeps it. ⚠ I called zparity dead once; it is not.
`default_nettype none
module zseam #(parameter int LW = 3) (
    input  var logic signed [LW-1:0] q [0:3][0:7],
    output var logic [3:0]           seam,
    output var logic [3:0]           p,
    output var logic [3:0]           m,
    output var logic [3:0]           balance,
    output var logic signed [1:0]    alimb [0:3],
    output var logic [2:0]           n_seam,
    output var logic                 rendezvous,
    output var logic [5:0]           pair_meet,
    output var logic                 fault
);
  logic signed [LW-1:0] wa [0:3], wb [0:3];
  always_comb begin
    for (int c = 0; c < 4; c++) begin
      // the w component IS limbs 0 and 1 of the golden quadruple
      wa[c] = q[c][0];
      wb[c] = q[c][1];
      seam[c]    = (wa[c] == '0) && (wb[c] == '0);
      // golden sign: b decides unless b == 0
      p[c]       = (wb[c] > 0) || ((wb[c] == '0) && (wa[c] > 0));
      m[c]       = (wb[c] < 0) || ((wb[c] == '0) && (wa[c] < 0));
      balance[c] = ~p[c] & ~m[c];
      alimb[c]   = p[c] ? 2'sd1 : (m[c] ? -2'sd1 : 2'sd0);
    end
    // ⚑ balance and seam must AGREE -- both mean "w == 0". Divergence is impossible and
    //   is therefore a FAULT, not a case.
    fault      = (|(p & m)) | (|(balance ^ seam));
    n_seam     = 3'(seam[0]) + 3'(seam[1]) + 3'(seam[2]) + 3'(seam[3]);
    rendezvous = (n_seam > 3'd1);
    pair_meet[0] = seam[0] & seam[1];
    pair_meet[1] = seam[0] & seam[2];
    pair_meet[2] = seam[0] & seam[3];
    pair_meet[3] = seam[1] & seam[2];
    pair_meet[4] = seam[1] & seam[3];
    pair_meet[5] = seam[2] & seam[3];
  end
endmodule
`default_nettype wire
