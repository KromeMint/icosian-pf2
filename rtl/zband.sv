// zband.sv -- GENERATED. THE EQUATORIAL H30 BAND: A RENDEZVOUS, NOT A MERGE.
//
//   The w==0 shell is 30 nodes, and the FOUR CLOCKS PARTITION IT EXACTLY:
//        clock 0 MERIDIONAL    : 4 crossings   phases 4,11,19,26        gaps 7,8,7,8
//        clock 1 GRAND OBLIQUE : 6 crossings   phases 5,12,13,20,27,28  gaps 7,1,7,7,1,7
//        clock 2 MINOR OBLIQUE : 6 crossings   phases 11,12,13,26,27,28 gaps 1,1,13,1,1,13
//        clock 3 EQUATORIAL   : 14 crossings  phases 2,5,7,8,...,29    gaps 3,2,1,3,1,2,3,...
//        4 + 6 + 6 + 14 = 30. Every equatorial node belongs to exactly ONE clock,
//        at a KNOWN PHASE. The band is a SCHEDULE, not a place.
//
//   ⚑ MERIDIONAL / GRAND OBLIQUE / MINOR OBLIQUE / EQUATORIAL, from measured geometry:
//     max|w| = 1.000 / 0.809 / 0.809 / 0.500, and the SVD spectra pair {0,3} and {1,2}
//     EXACTLY as the group's coset pairs do.
//   ⛔ NOT N/S/E/W. 4, 6, 6, 14 is not a compass -- naming them by
//      direction would imply a four-fold symmetry the measurement denies. Clocks 1
//      and 2 share a gap MULTISET {7,1,7,7,1,7} vs {1,1,13,1,1,13} rotated, which is
//      the coset pairing appearing as a TIMING relation; 0 and 3 are the sparse and
//      dense ones. The honest coordinate is CADENCE.
//
//   ⚑ WHY A RENDEZVOUS DETECTOR AND NOT A MERGE: walked in lockstep the pairwise
//     shell is CONSTANT for a whole revolution (five pairs at phi/2, pair 0-3 at 1/2)
//     because the tick preserves dot products. So the inter-clock geometry is fixed at
//     seed and never recomputed. What VARIES is WHO IS AT THE EQUATOR WHEN -- and that
//     is what this top reports.
//   ⚑ The tick keeps 10 of 30 equatorial nodes on the equator: the band is neither
//     invariant nor escaped. It is crossed at a fixed rhythm.
//
//   ⛔ The crossing masks below are NOT an address decode. They are a 30-bit constant
//      per clock, indexed by that clock's OWN phase counter -- the datum's own time.
//
//   ⚑⚑ THE BAND IS A SCHEDULER, AND IT HAS AN EXCLUSION RULE. Measured rendezvous
//      counts (phases where both clocks are at the band), all 15-periodic:
//        MERID-GRAND  0   <- THE ONLY PAIR THAT NEVER MEETS
//        MERID-MINOR  2        MERID-EQUAT  2   (coset PARTNERS)
//        GRAND-MINOR  4   (coset PARTNERS)      GRAND-EQUAT  4
//        MINOR-EQUAT  4
//   ⚑ THE BAND RESOLVES A DEGENERACY THE SHADOW COUPLING CANNOT: both partner pairs
//     couple at 420 and are identical by that measure, but the AXIS partners meet
//     TWICE and the OBLIQUE partners meet FOUR times.
//   ⚑ The equatorial clock is at the band 14 of 30 phases and gates 4 of 6 crossings
//     for each oblique but only 2 of 4 for the meridional -- it carries the schedule,
//     which fits its being the flattest (max|w| = 0.500, path 12.94).
//   The visit word is a fixed 15 slots, EMGEEEMMEGMEGME, twice per revolution, 30
//   visits partitioning the band exactly.
`default_nettype none
module zband (
    input  var logic [4:0] phase [0:3],   // each clock's own phase, from zclock4
    output var logic [3:0] at_band,       // which clocks are ON the equator now
    output var logic       rendezvous,    // two or more at once
    output var logic [2:0] n_at_band,     // how many
    output var logic [5:0] pair_meet,     // which of the six pairs are co-present
    output var logic       excluded       // the MERID-GRAND pair is co-present
                                          // (must NEVER assert: measured 0/30)
);
  localparam logic [29:0] CROSS0 = 30'b000100000010000000100000010000;   // 4 crossings
  localparam logic [29:0] CROSS1 = 30'b011000000100000011000000100000;   // 6 crossings
  localparam logic [29:0] CROSS2 = 30'b011100000000000011100000000000;   // 6 crossings
  localparam logic [29:0] CROSS3 = 30'b101100110100100101100110100100;   // 14 crossings
  always_comb begin
    at_band[0] = CROSS0[phase[0]];
    at_band[1] = CROSS1[phase[1]];
    at_band[2] = CROSS2[phase[2]];
    at_band[3] = CROSS3[phase[3]];
    n_at_band  = 3'(at_band[0]) + 3'(at_band[1]) + 3'(at_band[2]) + 3'(at_band[3]);
    rendezvous = (n_at_band > 3'd1);
    // the six pairs, in the canonical order (0,1)(0,2)(0,3)(1,2)(1,3)(2,3)
    pair_meet[0] = at_band[0] & at_band[1];
    pair_meet[1] = at_band[0] & at_band[2];
    pair_meet[2] = at_band[0] & at_band[3];
    pair_meet[3] = at_band[1] & at_band[2];
    pair_meet[4] = at_band[1] & at_band[3];
    pair_meet[5] = at_band[2] & at_band[3];
    // MERID-GRAND is pair 0 and is measured to NEVER co-occur. This is the
    // live assertion of that: if it ever fires, the schedule is wrong.
    excluded = pair_meet[0];
  end
endmodule
`default_nettype wire
