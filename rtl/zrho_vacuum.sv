// =====================================================================================
// zrho_vacuum.sv -- THE CORRECTED rho_hat PATH. VACUUM rho_hat IS ZERO, AND IT IS FORCED.
//
// REPLACES THE MAGNITUDES IN zforce_class.sv, KEEPS ITS CLASS DECODE VERBATIM.
// ⛔ zforce_class.sv AND force_class.vh ARE NOT DELETED AND ARE NOT EDITED. They remain on
//   disk and remain the live path until the call site is moved. This module sits beside
//   them so the swap is one instantiation and the old build is one `git show` away.
//
// === WHY THE OLD MAGNITUDES ARE WRONG -- FOUR INDEPENDENT MEASUREMENTS ===
//   RHO_A = { 705, -2865,  -968,  -942}   RHO_B = {-1062, 1827, 754, 464}  over 1024
//   i.e. -56.7 / +5.1 / +14.1 / -10.7 degrees by class. Convicted:
//   1. ILLEGAL BY F15. Kernel weight 696/5 -- an EXACT nonzero rational, with a working
//      positive control (a kernel vector reads 16) and negative control (uniform reads 0).
//      F15's kernel identity: walk rank 95 = 120 - 25 = 5^2, verified exactly. "What
//      adjacency cannot see it cannot weigh."                                      [M145]
//   2. FALSELY PRECISE. The source doc's own fit errors (0.0061/0.0046/0.0018/0.0013
//      arcsec) match TO THE PRINTED DIGIT against the 0.1-DEGREE ROUNDED decimals -- so
//      18-bit Z[phi] limbs were fitted to a datum known to 360 arcsec. 59,016x.      [M145]
//   3. WRONG CARRIER. F11 writes rho_hat with subscript e -- THE EDGE (720 undirected /
//      1440 directed). This is a per-NODE class table. The node carrier is SIX-FOLD
//      coarser: the tick has 24 undirected edge classes against 4 node loops, and the
//      node-projection has NULLITY 20 of 24.                                        [M153]
//   4. NONZERO WHERE VACUUM FORCES ZERO. A per-node-CLASS CONSTANT is state-independent,
//      hence a VACUUM quantity -- and vacuum rho_hat is ZERO.                        [M154]
//
// === WHY ZERO IS FORCED, NOT CHOSEN ===
//   F1: "the overlap |<a,b>|^2 is the native ('Born') probability amplitude, derived cold."
//   F5: an edge's intrinsic element is the transport s = b.abar.
//   MEASURED: there is exactly ONE distinct Born multiset over ALL 120 carrier elements --
//   GROUP HOMOGENEITY (2I is a group, so the shell census around any element is the same by
//   left-translation). And that multiset IS zdot.sv's nine shells:
//       (-4,0)1 (-2,0)20 (-2,2)12 (0,-2)12 (0,0)30 (0,2)12 (2,-2)12 (2,0)20 (4,0)1 = 120
//   ⇒ S(rho_e||Haar) = 0.522828565038663 on ALL 720 EDGES, so rho_hat_e = S - <S> == 0
//     IDENTICALLY. STRUCTURAL, not numerical: the claim is a multiset identity IN INTEGERS,
//     not the 2.22e-16 float spread. F11: "flat vacuum, sources are the deviation."   [M154]
//   ⚑ Positive control that the measurement is not a dead function: S(uniform) = 0 exactly,
//     S(one-node defect) = 0.0204 nonzero. The pipeline CAN see structure.
//
// ⛔⛔ WHAT THIS MODULE DOES NOT DO, AND AN ENGINE BUILT ON IT MODELS VACUUM ONLY:
//   A DEFECT-BEARING rho_hat is C7's sag profile x = SUM_k P^k (e_defect - u) -- a
//   GEOMETRIC SERIES IN THE WALK contracting at phi/2, holonomic, 12 FIXED WIRE
//   PERMUTATIONS + 12 ADDS per hop, no divider (M144). IT IS NOT BUILT. `defect_a/b` and
//   `defect_en` are the hook, and they are TIED OFF to zero here. THAT IS A NAMED HOLE.
//   Do not read "rho_hat = 0" as "the force model is complete".
//
// ⛔ NO MASS, NO ENERGY, NO COUPLING, NO alpha. Every constant is 0, a bit index, or a
//   group order (2, 3, 4).
// =====================================================================================
`default_nettype none

// ⛔⛔ MEASURED, AND IT CORRECTED THIS FILE: with the defect hook always present this
//   module synthesised to 40 LUT against zforce_class's 12 -- 3.3x WORSE. The vacuum value
//   is FREE (zero is a literal); THE 28 EXTRA LUT WERE TWO 18-BIT RUNTIME MUXES FOR A HOOK
//   THAT IS TIED OFF. That is dead provision, and M58's fix applies: put it behind a
//   parameter and tie it off AT THE CALL SITE, not inside the verified module.
//   ⇒ DEFECT_HOOK = 0 (the default) elides the mux entirely, so a VACUUM-ONLY build pays
//     NOTHING for a defect path it does not use.
module zrho_vacuum #(
    parameter int LW = 3,           // w-limb width, signed. The plate needs |a| <= 2.
    parameter bit DEFECT_HOOK = 1'b0  // 0 = vacuum only, rho_hat is a literal zero
) (
    // The w limb of the current node, as a Z[phi] pair over 2: w = (a + b*phi)/2.
    input  var logic signed [LW-1:0] w_a,
    input  var logic signed [LW-1:0] w_b,

    // THE DEFECT HOOK -- tied off by the caller until C7 is built. See the header.
    input  var logic signed [17:0]   defect_a,
    input  var logic signed [17:0]   defect_b,
    input  var logic                 defect_en,

    output var logic        [1:0]    cls,
    output var logic signed [17:0]   rho_a,
    output var logic signed [17:0]   rho_b,
    output var logic                 class_valid,
    // HIGH when rho_hat is the forced vacuum value. A reader for the claim itself, so a
    // downstream block cannot silently assume a defect is present.
    output var logic                 vacuum
);

  // ---- THE CLASS DECODE: CARRIED OVER VERBATIM FROM zforce_class.sv.
  //      M132: the class rides WITH the node -- the trace IS the w limb pair, so
  //      cls = (w_b != 0) ? 3 : 2 - |w_a| reproduces element order from the group 120/120
  //      and retires 240 bits of label-indexed ROM. THIS HALF WAS ALWAYS RIGHT.
  logic [1:0] abs_a;
  always_comb abs_a = w_a[LW-1] ? 2'(-w_a) : 2'(w_a);

  // ⛔ ONE always_comb PER OUTPUT (M114: one block writing several outputs made
  //    -debug off and -debug typical give OPPOSITE verdicts).
  always_comb cls = (w_b != '0) ? 2'd3 : (2'd2 - abs_a);

  // ---- THE CORRECTED MAGNITUDES. VACUUM rho_hat IS ZERO ON EVERY CLASS.
  //      ⚑ This is not a table. There is no RHO_A/RHO_B array, no RHO_SCALE, and no index:
  //        the value does not depend on `cls` AT ALL, which is exactly what "rho_hat is
  //        constant on every edge" means. A constant is free only as a literal in the
  //        source, and zero is the cheapest literal there is.
  //      ⛔ AND THE HOOK IS BEHIND A PARAMETER, MEASURED: with it always present this cost
  //        40 LUT against the old module's 12. Elided, the vacuum path is FREE.
  if (DEFECT_HOOK) begin : g_hook
    always_comb rho_a = defect_en ? defect_a : 18'sd0;
    always_comb rho_b = defect_en ? defect_b : 18'sd0;
    always_comb vacuum = ~defect_en;
  end else begin : g_vacuum_only
    always_comb rho_a = 18'sd0;
    always_comb rho_b = 18'sd0;
    always_comb vacuum = 1'b1;
  end

  // ---- The nine legal w limbs, stated positively rather than as a denylist.
  //      Kept because an out-of-plate limb would otherwise decode silently to class 3.
  always_comb begin
    unique case ({w_b != '0, abs_a})
      {1'b0, 2'd0},                       // (0,0)        order 4
      {1'b0, 2'd1},                       // (+-1, 0)     orders 3, 6
      {1'b0, 2'd2}: class_valid = 1'b1;   // (+-2, 0)     orders 1, 2
      {1'b1, 2'd0},                       // (0, +-1)     orders 5, 10
      {1'b1, 2'd1}: class_valid = 1'b1;   // (+-1, -+1)   orders 5, 10
      default:      class_valid = 1'b0;   // |a| = 2 with b != 0 occurs on NO node
    endcase
  end

endmodule

`default_nettype wire
