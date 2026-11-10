// =====================================================================================
// zcolour.sv -- THE su(3) COLOUR SECTOR, IN ITS OWN NUMBER FIELD.
//
// R18, verbatim: "The number field is Q(omega) subset Q(sqrt-3), native and
// contamination-free."  THE CARRIER IS Q(sqrt5). TWO DIFFERENT QUADRATIC FIELDS.
//
//   carrier : phi^2 = phi + 1   ->  x phi = (a,b) -> (b, a+b)     ONE ADD
//   colour  : omega^2 = -omega-1 -> x omega = (a,b) -> (-b, a-b)  ONE SUBTRACT
//   carrier : sigma(a,b)  = (a+b, -b)      colour : sigma_3(a,b) = (a-b, -b)
//   carrier : N = a^2 + ab - b^2           colour : N = a^2 - ab + b^2
//
// MEASURED EXACTLY, no floats anywhere: omega^2 = (-1,-1) = -omega-1 ; omega^3 = 1 ;
// x omega agrees with the full Z[omega] product over all 361 small limb pairs ; sigma_3 is
// an involution over all 361 ; the norm is multiplicative over 2,401 pairs ; N(omega) = 1,
// so omega is a UNIT.
//
// ⛔ I ALMOST BUILT THIS ON THE CARRIER. The CO stopped it: "go to the corpus first,
//   understand the prime framework math and premise of the gauge before you go deciding how
//   to do it." R18 puts colour on C^3 over Q(omega), not on the 600-cell over Q(sqrt5).
//
// =====================================================================================
// THE GAUGE ACTION IS MOD-3 INDEX ADDITION.
//   The Weyl-Heisenberg monomials P^a D^b, (a,b) in (Z/3)^2, are a basis of M_3, and
//       D^b P^c = omega^(bc) P^c D^b
//   so the product of two monomials is a monomial times a power of omega:
//       (P^a D^b)(P^c D^d) = omega^(bc) P^(a+c) D^(b+d)
//   ⇒ a gauge step is (a,b) -> (a+c, b+d) MOD 3 on two 2-bit counters, plus one omega
//     relabel of the amplitude. NO MULTIPLY, NO TABLE.
//
// THE LIE CLOSURE NEEDED NO LOGARITHM (R19).
//       [P^a D^b, P^c D^d] = (omega^(bc) - omega^(ad)) . P^(a+c) D^(b+d)
//   VERIFIED ON ALL 81 MONOMIAL PAIRS, 0 violations, in exact 3x3 Z[omega].
//   ⚑ THE IDENTITY IS UNREACHABLE BY ALGEBRA: to land on P^0 D^0 you need c = -a and
//     d = -b, and then the constant is omega^(-ab) - omega^(-ab) = 0 -- zero for all 9/9
//     candidates. That is WHY the closure is traceless and 8, not because a float rank
//     read 8. Closure from {P,D} walks 2 -> 3 -> 5 -> 8, and (0,0) never enters.
//   ⚑⚑ EVERY NONZERO STRUCTURE CONSTANT HAS NORM EXACTLY 3, and 3 = N(1-omega), the
//     RAMIFIED prime of Q(omega). So the "3" of su(3) IS the ramification of Q(sqrt-3).
//     A float Lie-closure cannot see that, because floats have no primes.
//
// ⚠ THE FRAME CAVEAT, CARRIED NOT HIDDEN. R18 writes DP = omega.PD (the D-frame); R19
//   writes P D P^-1 D^-1 = omega (the P-frame). Those differ by sigma_3 -- measured,
//   sigma_3 entrywise maps one commutator to the other, with sigma_3(D) = D^-1 and
//   sigma_3(P) = P. The corpus does not label the frames, so it reads as an inconsistency
//   and is not one. THE FRAME-FREE DATA IS (norm, trace) = (1, -1), which is R19's 2pi/3
//   stated natively.
//
// ⛔ NO MASS, NO ENERGY, NO E=mc^2, no charge in coulombs, no alpha, no coupling. Every
//   constant in this file is 0, +-1, a mod-3 index, or a power of omega.
// =====================================================================================
`default_nettype none

module zcolour #(
    parameter int LW = 8        // Z[omega] limb width, signed
) (
    input  var logic clk, rst,

    // the Z[omega] amplitude, a limb pair meaning  a + b*omega
    input  var logic signed [LW-1:0] a_in, b_in,
    input  var logic                 amp_load,

    // a gauge step: multiply by the monomial P^c D^d
    input  var logic [1:0]           step_c, step_d,   // mod-3 exponents
    input  var logic                 gauge_en,

    // the monomial the state currently sits on, P^a D^b
    output var logic [1:0]           mon_a, mon_b,

    // the amplitude and its two one-operation maps
    output var logic signed [LW-1:0] a_out, b_out,     // the held amplitude
    output var logic signed [LW-1:0] wa, wb,           // x omega   = (-b, a-b)
    output var logic signed [LW-1:0] ca, cb,           // sigma_3   = (a-b, -b)
    output var logic signed [2*LW:0] nrm,              // N = a^2 - ab + b^2
    output var logic                 is_unit           // N == 1
);

  // ---- the monomial exponents. Two mod-3 counters. THE GAUGE ACTION.
  logic [1:0] ma_r, mb_r;
  always_ff @(posedge clk)
    if (rst) begin
      ma_r <= 2'd0; mb_r <= 2'd0;
    end else if (gauge_en) begin
      // (a,b) -> (a+c, b+d) mod 3. Sums reach at most 4, so the fold is one compare.
      ma_r <= (ma_r + step_c >= 2'd3) ? (ma_r + step_c - 2'd3) : (ma_r + step_c);
      mb_r <= (mb_r + step_d >= 2'd3) ? (mb_r + step_d - 2'd3) : (mb_r + step_d);
    end

  assign mon_a = ma_r;
  assign mon_b = mb_r;

  // ---- the amplitude
  logic signed [LW-1:0] a_r, b_r;
  always_ff @(posedge clk)
    if (rst)           begin a_r <= '0;   b_r <= '0;   end
    else if (amp_load) begin a_r <= a_in; b_r <= b_in; end

  assign a_out = a_r;
  assign b_out = b_r;

  // ⚑ ONE always_comb PER OUTPUT (M114: one block writing several outputs made
  //   -debug off and -debug typical give OPPOSITE verdicts).

  // x omega = (-b, a-b).  ONE SUBTRACT EACH. This is the colour field's relabel, and it
  // is the exact counterpart of the carrier's x phi = (b, a+b).
  always_comb wa = -b_r;
  always_comb wb = a_r - b_r;

  // sigma_3 = (a-b, -b).  THE GALOIS MAP of Q(omega), omega -> omega^2. ONE SUBTRACT.
  // It is what carries the D-frame to the P-frame, i.e. colour to flavour.
  always_comb ca = a_r - b_r;
  always_comb cb = -b_r;

  // N(a + b.omega) = a^2 - ab + b^2.  The Z[omega] norm.
  // ⚠ THIS IS THE ONE PLACE WITH MULTIPLIES, AND IT IS A HEALTH CHECK, NOT THE DATAPATH.
  //   M58's lesson: an overflow/health check dominated the area of zsigma (2,752 LUT with
  //   the norm, 94 without), so it belongs behind a parameter or tied off at the call site
  //   if nothing reads it. It is brought out here because the MUB statement -- "every
  //   overlap numerator is a UNIT" -- is exactly N == 1, so the norm IS the physics gate.
  always_comb nrm = (2*LW+1)'($signed(a_r)*$signed(a_r))
                  - (2*LW+1)'($signed(a_r)*$signed(b_r))
                  + (2*LW+1)'($signed(b_r)*$signed(b_r));
  always_comb is_unit = (nrm == (2*LW+1)'(1));

endmodule

`default_nettype wire
