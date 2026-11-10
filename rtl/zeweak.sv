// =====================================================================================
// zeweak.sv -- THE ELECTROWEAK GRADING. THREE BITS, BECAUSE IT WAS ALREADY IN THE CLOCK.
//
// F14 (C-PrimeFramework_FieldEquationsV_3), verbatim:
//     Y = -(t/3 + w/2) mod 1;   Y6 = -(2t + 3w) mod 6;   t/3 + w/2 + Y in Z
//     "the central character splits vector {1,3,3',4,5} / spinor {2,2',4',6}"
//     "Y6 = -(2t+3w) carries PRIME COEFFICIENTS 2,3"
//     "Realises (SU(3)xSU(2)xU(1))/Z6 at group level from two native gradings"
//
// WHAT = WHERE. MEASURED, not assumed:
//   ord(C) = 30 = 2 . 3 . 5, so by CRT the TICK'S OWN PERIOD CONTAINS Z/2 x Z/3 -- exactly
//   the two gradings F14 needs. With t = k mod 3 and w = k mod 2, F14's formula collapses:
//
//       (k mod 6)  ==  -(2(k mod 3) + 3(k mod 2))  mod 6      0 MISMATCHES over 30 phases
//
//   So Y6 IS THE TICK PHASE MOD 6. One tick advances it by EXACTLY +1 (measured 120/120 on
//   the carrier). Hence:
//       w = Y6[0]           -- A WIRE (duality / the vector-spinor bit)
//       t = Y6 mod 3        -- a 3-bit -> 2-bit decode (triality / flavour)
//   Nothing is looked up. No multiply, no table, no transcendental.
//
// ⛔ IT NEEDS STATE, AND I AM NOT PRETENDING OTHERWISE. Y6 is NOT a function of the node:
//   the tick has FOUR disjoint 30-cycles, each with its own arbitrary origin, and shifting
//   ONE cycle's origin changes Y6 at 30 of 120 nodes (measured). So this cannot be a limb
//   decode the way zforce_class is.
//   ⚑ But mod-6 is the MINIMAL state and that was measured too: mod-4 fails 18/30, mod-5
//     fails 25/30, mod-7 fails 23/30. A mod-30 counter also works -- (k mod 30) mod 6 =
//     k mod 6 -- but costs 5 bits instead of 3.
//
// ⚑ WHY THIS IS NOT THE FORBIDDEN INDEX. The standing order bans a phase->VALUE TABLE:
//   "If it maps a NAME to a PLACE it does not belong." This maps nothing. Y6 IS the counter
//   value; t and w are slices of those same three bits. THE DATUM IS ITS OWN ADDRESS. And
//   persistence is the tick: the only thing that advances it is tick_en.
//
// ⛔⛔ WHAT THIS MODULE DELIBERATELY DOES NOT DO -- the CO's constraint was "no mass-energy
//   equivalency, no contamination", and these are omissions by instruction, not gaps:
//   · NO ELECTRIC CHARGE. F14: "Gell-Mann-Nishijima Q = T3 + Y is MASS-FOUNDED and NOT
//     used." So Q is not computed here and must not be added downstream from this module.
//   · NO MASS, NO ENERGY, NO E=mc^2, no alpha, no epsilon_0, no mu_0, no GeV. Every constant
//     in this file is a group order (2, 3, 6) or a bit index.
//   · NO ANOMALY CLAIM. F14 grades Sum Y6 = Sum Y6^3 = 0 as CONDITIONAL on content (K2).
//     Over the six residues plainly, Sum Y6 = 15 and Sum Y6^3 = 225 -- neither 0 mod 6.
//     Cancellation requires a multiplet content that is not on disk.
//   · NO PARITY CLAIM. F13's own caveat: L-hom / R-antihom "holds for EVERY non-abelian
//     group and does not by itself select physical LEFT-handedness ... the identification
//     with observed weak parity violation is COMPARISON, not a forcing." So `w` is named
//     the DUALITY bit, never "handedness".
//   · su(2)_R is F13's EM CANDIDATE and is graded K2 (CONDITIONAL). Measured: R(2I) is in
//     the commutant of L(2I) (120/120), and the largest cyclic RIGHT action is order 10 --
//     so a U(1) on this lattice is Z/10, a finite cyclic group, not a continuous circle.
//     This module supplies the GRADING the corpus specifies; it does not assert an EM field.
//
// ⚑ THE Z/5 FACTOR IS LEFT ALONE ON PURPOSE. Z/30 = Z/2 x Z/3 x Z/5 splits as
//   duality x triality x the Dirac decagon (F13: "the order-5/10 classes carry the Dirac
//   sector"). Measured: all five values of k mod 5 remain reachable from every Y6, so the
//   two factors are independent and nothing here consumes the Dirac one.
// =====================================================================================
`default_nettype none

module zeweak (
    input  var logic clk, rst,
    input  var logic tick_en,          // the SAME tick that advances the carrier

    output var logic [2:0] y6,         // F14's Y6. THE VALUE IS THE GRADING.
    output var logic [1:0] t,          // triality  = Y6 mod 3   (Z/3, flavour)
    output var logic       w,          // duality   = Y6 mod 2   (Z/2, vector/spinor)
    output var logic       spinor,     // 1 = spinor sector {2,2',4',6}, 0 = vector
    output var logic       y6_valid    // HIGH while y6 is in range 0..5
);

  // ---- the counter. Three bits, mod 6, +1 per tick. This IS Y6.
  logic [2:0] y6_r;
  always_ff @(posedge clk)
    if (rst)          y6_r <= 3'd0;
    else if (tick_en) y6_r <= (y6_r == 3'd5) ? 3'd0 : (y6_r + 3'd1);

  assign y6 = y6_r;

  // ⚑ ONE always_comb PER OUTPUT. M114: a single block writing several outputs made
  //   -debug off and -debug typical give OPPOSITE verdicts.

  // w = Y6 mod 2 -- A WIRE, not a computation.
  always_comb w = y6_r[0];

  // t = Y6 mod 3, a 3-bit -> 2-bit decode over the six legal states.
  always_comb begin
    unique case (y6_r)
      3'd0: t = 2'd0;
      3'd1: t = 2'd1;
      3'd2: t = 2'd2;
      3'd3: t = 2'd0;
      3'd4: t = 2'd1;
      3'd5: t = 2'd2;
      default: t = 2'd0;      // 6 and 7 are unreachable; see y6_valid
    endcase
  end

  // The central character's split. F14: vector {1,3,3',4,5} / spinor {2,2',4',6}, and the
  // splitting datum is exactly w -- MEASURED on the character table (M133), MATCH True.
  always_comb spinor = y6_r[0];

  // ⛔ y6 == 6 or 7 is unreachable by construction, so this flag can never drop. It is
  //   brought out ANYWAY, because M114: an unobserved output is a removable output, and an
  //   out-of-range counter state must be observable rather than silently decoded to t=0.
  always_comb y6_valid = (y6_r <= 3'd5);

endmodule

`default_nettype wire
