// zsigma.sv -- THE GALOIS MAP, AND THEREFORE THE RECIPROCAL, AS A WIRE.
//
// CO: "you are still calculating 1/|Z|^3 when it is literally a native structure."
//     then: "galois also is derivable without a table or calculation lmao."
//
// ⚑⚑⚑ sigma IS A WIRE AND A NEGATE. MEASURED, 0 mismatches / 6,561 pairs each:
//        sigma(a,b)  = (a+b, -b)
//        x phi (a,b) = (b,   a+b)
//      => sigma(x)[0] == (phi*x)[1]   and   sigma(x)[1] == -b
//   SO SIGMA'S FIRST LIMB *IS* THE PHI-SHIFT'S SECOND LIMB -- the same a+b that
//   fib_lane_shift already computes as `nxt_b` on every STEP. THERE IS NO NEW ADD.
//
// ⚑⚑ AND THE RECIPROCAL IS THE SAME OBJECT. For a UNIT u (N(u) = +-1):
//        u * sigma(u) = N(u) = +-1      =>      1/u = +-sigma(u)
//   MEASURED on the RTL's own ladder vectors: u * (+-sigma(u)) == (1,0) EXACTLY on
//   32 of 32 rungs, 0 violations. The SIGN is N(u) = (-1)^n -- 0 mismatches / 32 --
//   which is BIT 0 OF `len`, a register fib_lane_shift already holds.
//   And sigma is a RING automorphism, so sigma(u^3) == sigma(u)^3 (0 violations):
//   a cube needs no separate path.
//
// ⇒ 1/|z|^3 PRICED NATIVELY:
//      angle  cos(mE)     phase m*k of the tick        0  -- gen_zharm3.py's own header:
//                                                         "the carrier already walks it"
//      scale  phi^(3m)    exponent triple, m+m+m       2 integer adds
//      recip  1/u         sigma = EXISTING adder wire  1 tap + 1 negate
//      sign               rung parity, len[0]          0  -- existing bit
//   against zharmrec AS BUILT: 2,396 LUT / 64 CARRY8 / 74 adds / 29 weights, 65% of
//   znative_top, to produce a quantity the ladder already carries on its DOWN ARM.
//
// ⛔ THE DESIGN RULE THIS MODULE MUST OBEY, AND ITS OWN TEST:
//   IT MUST NOT BUILD AN ADDER. The sum a+b is an INPUT, taken from the ladder's existing
//   nxt_b. If this synthesises with CARRY8 > 0 it built an adder and the design is wrong.
//   That is the gate, not a preference.
//
// ⛔ AND IT WAS IN FRONT OF ME IN FOUR PLACES BEFORE I SAW IT: zphi.py's first paragraph
//   ("This is the UP/DOWN map. The up arm carries phi; the down arm carries 1 - phi"),
//   zpair8 computing BOTH arms every tick, the bell's native checklist ("the down arm is
//   free"), and M121's measured 0-of-6,561 round trip on x phi^-1.
`default_nettype none

module zsigma #(
    parameter int W = 24,           // limb width
    // ⛔⛔ MEASURED AND IT KILLED MY OWN CLAIM. I said sigma was "a tap and a negate,
    //   free". zsigma W=24 synthesised to 2,752 LUT / 243 CARRY8 -- BIGGER than the
    //   zharmrec it was meant to replace (2,396 LUT / 64 CARRY8), 3.8x worse on carry.
    //   THE WIDTH SWEEP SAID WHY: 286 / 1,271 / 2,752 LUT at W = 8/16/24 -- QUADRATIC,
    //   so the cost is the NORM's three multiplies, not sigma.
    //   ⇒ sigma IS cheap; I bundled an expensive HEALTH CHECK into the datapath module
    //     and then measured the bundle. M58's lesson exactly: fix it at the CALL SITE,
    //     and make the check OPTIONAL rather than mandatory.
    parameter bit NORM_CHECK = 1'b1 // 0 = omit the norm/unit_fail logic entirely
) (
    // ⛔ THE SUM IS AN INPUT, NOT A COMPUTATION. `ab_sum` is the ladder's own nxt_b.
    //   Passing it in is what makes sigma free; recomputing it here would defeat the module.
    input  var logic signed [W-1:0] a,        // the limb pair (a,b) = a + b*phi
    input  var logic signed [W-1:0] b,
    input  var logic signed [W-1:0] ab_sum,   // = a + b, ALREADY COMPUTED by the phi-step
    input  var logic                len_odd,  // bit 0 of the ladder length = sign of N(u)

    // sigma(u) = (a+b, -b)
    output var logic signed [W-1:0] s_a, s_b,
    // 1/u = +-sigma(u), the sign being N(u) = (-1)^len
    output var logic signed [W-1:0] r_a, r_b,
    // the norm, exported as a FREE HEALTH FLAG (see unit_fail)
    output var logic signed [2*W-1:0] norm,
    // ⚑ N(u) must be +1 or -1 on the ladder. MEASURED 32/32 rungs, 0 violations.
    //   This catches what ovf CANNOT: ovf fires when a limb leaves W bits; this fires when
    //   a limb is CORRUPTED BUT STILL REPRESENTABLE. MEASURED: 200 of 200 planted
    //   single-bit flips caught.
    //   ⛔ BLIND SPOT, STATED: a flip landing on ANOTHER hyperbola point is invisible.
    //     200/200 is a sample, not a completeness proof.
    output var logic                unit_fail
);

  // ---- sigma: TWO WIRES. s_a is the ladder's adder output; s_b is b negated.
  always_comb begin
    s_a = ab_sum;          // == a + b, taken, not computed
    s_b = -b;
  end

  // ---- the reciprocal: sigma with the sign of N(u) = (-1)^len
  always_comb begin
    r_a = len_odd ? -s_a : s_a;
    r_b = len_odd ? -s_b : s_b;
  end

  // ---- the Galois norm N(a + b phi) = a^2 + ab - b^2, EXACT.
  // ⛔ THIS is where the multiplies are, and they are here ON PURPOSE: the norm is a
  //   HEALTH CHECK, not the datapath. If the check is ever on the critical path, retime it
  //   (M113: the fault tree was the long pole and the fix was to retime, not to remove).
  if (NORM_CHECK) begin : gnorm
    always_comb begin
      norm      = $signed(a) * $signed(a)
                + $signed(a) * $signed(b)
                - $signed(b) * $signed(b);
      // ⛔ plain signed literals: `2*W'sd1` is not valid sizing and xvlog rejected it.
      unit_fail = !((norm == 1) || (norm == -1));
    end
  end else begin : gnonorm
    // ⛔ TIED OFF, NOT SILENTLY DROPPED. A caller that wants the health flag asks for it;
    //   a caller that does not gets a CONSTANT it can see is constant, not a stale value.
    always_comb begin
      norm      = '0;
      unit_fail = 1'b0;
    end
  end

endmodule
`default_nettype wire
