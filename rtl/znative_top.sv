// znative_top.sv -- THE FULL MANIP STACK, NATIVE MEMBERSHIP.
//
// ⛔⛔⛔ WHAT THIS CHANGES FROM zmanip_top, AND WHY. zmanip_top stays on main as the
//   record of the drift; this does not replace it.
//
//   OUT: zband, ztrit       -- PHASE->VALUE TABLES (4 + 8 x 30-bit masks indexed by a
//                              5-bit counter) for facts the w limb pair holds directly.
//                              zseam reproduces every one of their outputs at 0/120.
//   OUT: cm[0:9]            -- THE PORT I SHOULD NEVER HAVE MADE. CO, 092310Z: "the
//                              force magnitude does NOT enter externally its part of
//                              the force solve!!" gen_zharm3.py had already said it:
//                              "cos(mE) IS PHASE m.k OF THE TICK -- 0 LUT, the carrier
//                              already walks it." The magnitude now comes from
//                              zharmrec, INTERNALLY.
//   OUT: anomaly_ok         -- zparity's (phase < 30) on a 5-bit counter is ALWAYS
//                              TRUE. A health output that CANNOT FIRE. Left unconnected.
//   IN:  zseam              -- the seam and the ternary sign READ OFF THE LIMBS.
//   IN:  zpair8, zpairform  -- the pair form's two arms, and z assembled with
//                              golden_mul_cp: THE CO'S OWN GOLDEN ARITHMETIC. That
//                              module was built and then LEFT OUT of zmanip_top while
//                              binary modules were in it. golden_mul_cp synthesises to
//                              ZERO LUT -- "a constant is free only as a literal",
//                              measured.
//   IN:  zharmrec           -- |z|^-3 as a Z[phi] RECURRENCE. Coefficients only
//                              +-phi, 1, 2, +-phi^-1: a wire, a shift, or ONE Fibonacci
//                              lane shift. 74 adds, 0 multipliers.
//   KEPT: zparity, FOR THE SPINOR SHEET ONLY -- MEASURED, no single limb separates the
//                              two sheets on any clock, so that bit is real state.
//                              C^15 = -q; the 30 IS the spinor cover (M72). I called
//                              this module dead once. It is not.
//
// ⚑⚑⚑ `golden_norm` IS NOW WIRED -- CO's order, "get my golden in there." zpairform emits
//   (znum, znscale): the value is znum/2^znscale, so the amplitude is an EXPONENT and not a
//   mantissa. s1*s2 becomes an exponent ADD, s^2 a shift, 1/s a negate. MEASURED on 1,440
//   real num integers before building: the normaliser fires on 64.4% of phases and up to 13
//   successive halvings are available -- the 18-bit numerator was carrying up to 13 bits of
//   pure padding. EMB and Ceres fire at EVERY phase.
// ⚑ zharmrec's readout is ALSO no longer one binary word: it emits (inv3_a, inv3_b), an
//   ℤ[φ] pair, and the 29 round(MU_n*phi) literals are gone (M116).
//
// ⛔ WHAT IS STILL NOT NATIVE, STATED SO IT IS NOT MISTAKEN FOR FINISHED:
//   · zharmrec's magnitude now carries its SCALE as a port (inv3_e, a literal). ⛔ And
//     golden_norm is deliberately NOT wired there -- MEASURED 26.7% firing, max 4
//     halvings, vs the pair form's 64.4% and 13. NECESSITY fails; do not rebuild it.
//   ⚑⚑ RETRACTED 100340Z: I wrote here that fib_lane_shift "carries W binary limbs and
//     its `len` is a COUNTER standing in for an exponent." BOTH HALVES ARE FALSE, and the
//     module's own header already said so.
//       · the limbs are an Z[phi] PAIR and head = phi^(len-1) * seed. VERIFIED IN
//         HARDWARE: fib_lane_vectors.vh's oracle IS the Fibonacci pairs ("phi^k has limbs
//         (F(k-1), F(k)) EXACTLY") and the TB reads FL_STEP steps=29 mismatches=0.
//         THE EXPONENT IS IN THE LIMBS. `len` does not stand in for it.
//       · `len` is OCCUPANCY -- the RANGE budget. Its job is SATURATION, not counting:
//         "a wrap would silently alias a far radius onto a near one."
//     ⚑ AND W=20 IS DERIVED, NOT CHOSEN: phi^29 needs exactly 20 signed bits, phi^30
//       needs 21, W=19 overflows at k=28. So W=20 is the MINIMUM width holding a full
//       NC=30 ladder, and NC=30 is ord(C). RANGE and RESOLUTION are MATCHED.
//     ⇒ fib_lane_shift was NATIVE ALL ALONG. Fifth module I have wrongly flagged by
//       reading the datapath and skipping the header.
//   · zclock4 keeps a 5-bit phase counter where the sheet needs 1 bit.
//   · the inter-body separation -- where amplitudes MULTIPLY and golden_norm earns its
//     keep at fixed width -- is NOT BUILT.
`default_nettype none

module znative_top #(parameter int W = 20, parameter int NC = 30,
                     // ⛔⛔ NORM IS A PRICED CHOICE AND THE PRICE IS LINEAR: MEASURED
                     //   195.25 LUT and 6.9 CARRY8 PER STAGE, timing dead flat at
                     //   +0.070 ns (the critical path is in u_harm, not here).
                     //     NORM  topLUT  topC8   u_pairLUT
                     //        0    3793    154         796
                     //        1    3983    160         986
                     //        2    4174    166        1177
                     //        4    4560    180        1563
                     //        8    5346    208        2349
                     //       13    6326    243        3329
                     // ⇒ DEFAULT 1, NOT 4. One stage is the MINIMUM that makes the
                     //   exponent LIVE -- at NORM=0 nscale is a constant, i.e. a LABEL
                     //   and not an exponent. Deeper reclaims more bits, but the raw
                     //   numerator is computed at full W BEFORE normalising, so W
                     //   cannot shrink and NOTHING CONSUMES THE RECLAIMED RANGE YET.
                     // ⇒ Paying 767 LUT for NORM=4 would be buying headroom no module
                     //   reads -- the same error class as the precision the physics
                     //   could not use (M56). RE-PRICE THIS when the inter-body
                     //   separation lands, because THAT is where amplitudes multiply
                     //   and golden_norm's own header warns C^30 needs 61 bits.
                     parameter int NORM = 1) (
    input  var logic clk, rst,
    input  var logic [3:0] adv,                      // advance each clock
    input  var logic       pair_en,                  // advance the pair-form arms
    input  var logic [1:0] rop,                      // radius op: HOLD/SEED/STEP/BACK
    input  var logic signed [W-1:0] seed_a, seed_b,  // the radius ladder seed
    input  var logic signed [2:0]   pair_seed [0:7], // the pair form's seed node
    input  var logic       harm_step,                // advance the harmonic lanes

    // ---- the state: the carrier itself, exported raw
    output var logic signed [2:0] q [0:3][0:7],
    output var logic [4:0] phase [0:3],              // ⛔ the sheet needs it; zseam does not
    output var logic [3:0] shell [0:5],              // zconjoin's measured constants

    // ---- the geometry, read off the limbs
    output var logic [3:0] seam, trit_p, trit_m, trit_bal,
    output var logic signed [1:0] alimb [0:3],
    output var logic [2:0] n_seam,
    output var logic       rendezvous,
    output var logic [5:0] pair_meet,
    output var logic       seam_fault,

    // ---- the spinor sheet (the one thing the limbs do not carry)
    output var logic [3:0] sheet, sheet_edge,

    // ---- the pair form
    // ⚑⚑⚑ THE PAIR WITH ITS EXPONENT. znum/2^znscale is the value; the exponent is
    //   HALF THE NUMBER, not metadata. golden_norm (the CO's module, unmodified) reclaims
    //   the padding -- MEASURED 64.4% of phases fire, up to 13 halvings available.
    output var logic signed [17:0] znum [0:7],       // z as 8 golden limbs
    output var logic signed [7:0]  znscale,          // ... over 2^znscale
    output var logic [NORM-1:0]    znorm_did,        // which chain stages fired
    output var logic       pair_coincide,            // the FOLD: k=0 and k=15 only
    output var logic       pair_exact_fail,

    // ⛔⛔⛔ THE ARMS ARE PORTS BECAUSE AN UNOBSERVED OUTPUT IS A REMOVABLE OUTPUT.
    //   These were internal wires with no consumer, probed hierarchically from the TB.
    //   MEASURED: `xelab -debug off` then PRUNED u_arms and pair_coincide read CONSTANT 0
    //   -- same RTL, same TB, OPPOSITE VERDICTS vs -debug typical. CO: "no need to prune
    //   a signal that can be used later and is cheap." The flag was never the fix; a
    //   READER is the fix. The inter-body separation consumes these anyway.
    output var logic signed [2:0] arm_u [0:7], arm_d [0:7],
    output var logic signed [3:0] arm_sum [0:7], arm_dif [0:7],

    // ---- the radius ladder
    output var logic signed [W-1:0] r_a, r_b,
    output var logic [$clog2(NC+1)-1:0] r_len,
    output var logic [3:0] r_ovf,

    // ---- the force magnitude, SOURCED INTERNALLY, AS AN ℤ[φ] PAIR
    // ⛔ WAS a single 34-bit `inv3`. zharmrec's old `val` summed its a-limb terms and its
    //   phi-limb terms into one word -- it FORMED `a + b*phi`, which the work order forbids
    //   outright, and it needed 29 literals holding round(MU_n*phi). MEASURED: that
    //   rounding cost 1.3968e-07 relative, the SAME ORDER as the eccentricity quantisation.
    //   In ℤ[φ] the phi multiply is (a,b)->(b,a+b), so for (MU_n,0) it is a RELABEL.
    output var logic signed [33:0] inv3_a, inv3_b,
    // ⚑ the SCALE as a port. The value is (inv3_a, inv3_b)/2^inv3_e. A literal => 0 LUT.
    //   ⛔ golden_norm is deliberately NOT on this readout: MEASURED 26.7% firing over
    //   30 ticks with max 4 halvings, against the pair form's 64.4% and 13. At 195+ LUT
    //   a stage that is decoration. The EXPONENT is what makes s1*s2 an add, not the
    //   normaliser -- I conflated those for five milestones.
    output var logic signed [7:0]  inv3_e,
    output var logic       harm_fault,

    // ---- health
    output var logic       exact_fail
);

  // ---------------------------------------------------------------- the four clocks
  zclock4 u_clocks (.clk(clk), .rst(rst), .adv(adv), .q(q), .phase(phase),
                    .shell(shell), .exact_fail(exact_fail));

  // ------------------------------------------- the seam and the trit, FROM THE LIMBS
  zseam #(.LW(3)) u_seam (
      .q(q), .seam(seam), .p(trit_p), .m(trit_m), .balance(trit_bal),
      .alimb(alimb), .n_seam(n_seam), .rendezvous(rendezvous),
      .pair_meet(pair_meet), .fault(seam_fault));

  // ------------------------------------------------- the spinor sheet, and ONLY that
  // ⛔ anomaly_ok IS DELIBERATELY UNCONNECTED: (phase < 30) on a 5-bit counter cannot
  //   fire. A health signal that cannot fail is worse than none -- it reads as proof.
  zparity u_sheet (.phase(phase), .sgn(sheet), .boundary(sheet_edge),
                   .anomaly_ok(/* UNCONNECTED ON PURPOSE -- cannot fire */));

  // --------------------------------------- the pair form, with the GOLDEN arithmetic
  zpairform #(.LW(3), .W(18), .SA(867), .SB(97), .WS(10), .NORM(NORM)) u_pair (
      .clk(clk), .rst(rst), .en(pair_en), .seed(pair_seed),
      .num(znum), .nscale(znscale), .norm_did(znorm_did),
      .exact_fail(pair_exact_fail));

  // the FOLD is a property of the two arms coinciding -- tapped from zpair8 directly so
  // it is observable, because "the arms coincide only at k=0 and k=15" is a claim the
  // hardware should be able to contradict.
  // ⚑ driven straight onto the ports -- no intermediate wire to go unread.
  logic pf_unused;
  zpair8 #(.LW(3)) u_arms (
      .clk(clk), .rst(rst), .en(pair_en), .seed(pair_seed),
      .qu(arm_u), .qd(arm_d), .sum(arm_sum), .diff(arm_dif),
      .coincide(pair_coincide), .exact_fail(pf_unused));

  // ----------------------------------------------------------- the radius, phi-ladder
  logic signed [W-1:0] rt_a, rt_b;
  fib_lane_shift #(.W(W), .NL(4), .NC(NC)) u_rad (
      .clk(clk), .rst(rst), .op(rop), .lane(2'd0),
      .seed_a(seed_a), .seed_b(seed_b),
      .head_a0(r_a), .head_b0(r_b), .tail_a0(rt_a), .tail_b0(rt_b),
      .len0(r_len), .ovf_lane(r_ovf));

  // --------------------------------- the force magnitude: NO PORT, IT IS THE SOLVE
  logic signed [4:0] hla [0:28], hlb [0:28];
  zharmrec u_harm (.clk(clk), .rst(rst), .step(harm_step),
                   .lane_a(hla), .lane_b(hlb),
                   .val_a(inv3_a), .val_b(inv3_b), .val_e(inv3_e), .fault(harm_fault));

endmodule
`default_nettype wire
