// zmanip_top.sv -- THE FULL MANIP STACK, RUN TOGETHER.
//   Every verified block in one elaboration, sharing one clock domain:
//     zclock4   four independent clocks (meridional / grand oblique / minor oblique /
//               equatorial), each state + ztick8, conjoined by six zdot instances
//     zband     the equatorial H30 rendezvous -- the four clocks partition the w==0
//               shell exactly (4+6+6+14 = 30), so the band is a SCHEDULE
//     zparity   the up/down plate sign = the half-period parity, phase[4]
//     fib_lane_shift  the phi-ladder radius, x phi and x phi^-1 both one add
//     zharm3    |z|^-3 as HARMONICS of the carrier -- the only form that clears the
//               physics floor. MEASURED on all 8 real DE441 body-epochs with properly
//               fitted elements: worst 2.01e-07, which is 47x UNDER the tightest
//               measured residual (9.51e-06 of a). zcasc3 reads 2.32e-04 on the same
//               arcs -- 24x ABOVE it -- and the np.polyfit fit reads 2.64e-04, 28x above.
//               zharm3 is also FLAT in eccentricity (5.6e-08 Venus to 2.0e-07 Mercury)
//               where zcasc3 degrades 15x and the fit degrades 1e9x.
//   ⛔ zcasc3 WAS in this slot. It is 2,060 LUT LARGER and 1,150x LESS ACCURATE. I put it
//      here because zharm3's INPUT WIRING was unresolved, and then let a wiring question
//      decide an accuracy question. The two are separate: zharm3 is correct and needs a
//      wiring answer; zcasc3 is wired and is not accurate enough.
//   ⛔ cm[0:9] = cos(mE) IS AN EXPOSED INPUT, not sourced internally. The claim that it
//      comes from the up/down arm sum is WRONG AS STATED -- the arm-sum ratio is
//      SEED-DEPENDENT (stdev to 5.77e-01), so it is not a scalar cosine.
`default_nettype none

module zmanip_top #(parameter int W = 20, parameter int NC = 30) (
    input  var logic clk, rst,
    input  var logic [3:0] adv,                 // advance each clock
    input  var logic [1:0] rop,                 // radius op: HOLD/SEED/STEP/BACK
    input  var logic signed [W-1:0] seed_a, seed_b,
    input  var logic signed [27:0] cm [0:9],    // cos(mE) -- EXPOSED, see header
    // ---- the state
    output var logic signed [2:0] q [0:3][0:7],
    output var logic [4:0] phase [0:3],
    // ---- the conjoin
    output var logic [3:0] shell [0:5],
    output var logic [3:0] at_band,
    output var logic       rendezvous,
    output var logic [2:0] n_at_band,
    output var logic [3:0] sgn, boundary,
    // ---- the radius and the force magnitude
    output var logic signed [W-1:0] r_a, r_b,
    output var logic [$clog2(NC+1)-1:0] r_len,
    output var logic signed [27:0] inv3,
    // ---- health
    output var logic       exact_fail,
    output var logic [3:0] r_ovf,
    output var logic       anomaly_ok
);
  zclock4 u_clocks (.clk(clk), .rst(rst), .adv(adv), .q(q), .phase(phase),
                    .shell(shell), .exact_fail(exact_fail));
  zband   u_band   (.phase(phase), .at_band(at_band), .rendezvous(rendezvous),
                    .n_at_band(n_at_band));
  zparity u_par    (.phase(phase), .sgn(sgn), .boundary(boundary),
                    .anomaly_ok(anomaly_ok));
  logic signed [W-1:0] ta, tb;
  fib_lane_shift #(.W(W), .NL(4), .NC(NC)) u_rad (
      .clk(clk), .rst(rst), .op(rop), .lane(2'd0),
      .seed_a(seed_a), .seed_b(seed_b),
      .head_a0(r_a), .head_b0(r_b), .tail_a0(ta), .tail_b0(tb),
      .len0(r_len), .ovf_lane(r_ovf));
  zharm3 #(.W(28), .S(24)) u_inv (.cm(cm), .inv3(inv3));
endmodule
`default_nettype wire
