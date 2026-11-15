// ztop_inj.sv -- THE INJECTIBLE TWIN OF ztop.sv. Same datapath, one one-shot override.
//
// Built as a PAIR with ztop.sv, per the convention on this machine:
//   icosian-216-machine/rtl: cell6_4 / cell6_inj, ring36_4 / ring36_inj,
//                            ring216_4 / ring216_inj
//   icosian-lattice-computer/silicon/coresident/interferometer: perm_inject_arm{,_ci,_inv}
// ⚠ CO reminded me of this convention 141100Z, after I had lost it -- and the worse miss was
//   that I had spent eight bells doing POINT-INJECTION PHYSICS IN PYTHON
//   (host/rho_hat_freedom.py 13/13, C7's sag profile, the 30-plaquette footprint) with the
//   hardware pattern sitting on the same machine, and never joined them. This is the join.
//
// ⛔⛔ WHY A ONE-SHOT AND NOT A HELD LEVEL -- the documented failure on this machine.
//   ring216_inj.sv, after Jip caught it 061520Z: a VIO commit takes MILLISECONDS, about
//   5,000,000 cycles at 100 MHz, so "NOTHING asserted from the host can last one cycle."
//   Holding the probe high re-forces the target EVERY cycle and the injected value "smears
//   along the whole orbit segment", while the oracle predicts exactly ONE override. Console
//   and oracle disagreed and it would have read as a HARDWARE FAULT.
//   => inj_arm is a LEVEL from the host. THIS MODULE EDGE-DETECTS IT and applies the override
//      on EXACTLY ONE evaluation. Same one-shot shape as sieve72_core.sv's power-up.
//
// THE ORACLE CONTRACT, stated here so the two cannot drift:
//   with inj_arm pulsed, on exactly ONE evaluation J is computed from the OVERRIDDEN trace
//   (inj_sel selects which of A, B, C; inj_a/inj_b carry the value), and from the TRUE trace
//   on every other evaluation. inj_seen is high for exactly that one evaluation.
//   The host-side oracle is pf/forcetop.py's J_of -- ALREADY GATED, PASS 7, 0 violations on
//   14,400 pairs. The RTL is checked against a gated oracle, NOT against a second copy of
//   itself (host/check_zphys.py:7 carries that rule).
// ⚑ inj_seen IS A PORT so the host MEASURES that the override landed instead of assuming it.
//   ring216_inj.sv: "a sequencer whose count cannot be checked is an assumption, not an
//   instrument."
//
// ⛔ PARITY IS THE PAIR'S WHOLE CLAIM: with inj_arm low this module must be BIT-IDENTICAL to
//   ztop on every vector. If it is not, the twin is a different circuit and the pair is a lie.
// ⛔ NO CLAIM THAT THIS INJECTS A PHYSICAL DEFECT. It overrides a trace. Whether a trace
//   override models F12's codim-3 defect is NOT ESTABLISHED and is not asserted here.
// ⛔ NO SILICON. NO PROGRAMMING. Do not restart ring216_inj.
`default_nettype none

module ztop_inj #(
    parameter int LW = 4,
    parameter int JW = 6 * LW + 8
) (
    input  wire                 clk,
    input  wire                 rst_n,

    input  wire signed [LW-1:0] a_a,
    input  wire signed [LW-1:0] a_b,
    input  wire signed [LW-1:0] b_a,
    input  wire signed [LW-1:0] b_b,
    input  wire signed [LW-1:0] c_a,
    input  wire signed [LW-1:0] c_b,

    // ---- injection: a LEVEL from the host, edge-detected here. One enable, one selector,
    //      one full-width value. No address, no table -- same shape as the 216 console's
    //      "one enable + one full-width value PER ORBIT PORT. No address."
    input  wire                 inj_arm,
    input  wire        [1:0]    inj_sel,   // 0 = A, 1 = B, 2 = C
    input  wire signed [LW-1:0] inj_a,
    input  wire signed [LW-1:0] inj_b,

    output logic signed [JW-1:0] j_a,
    output logic signed [JW-1:0] j_b,
    output logic signed [JW-1:0] w_a,
    output logic signed [JW-1:0] w_b,
    output logic                 inj_seen
);
  // ---- the one-shot. A held inj_arm fires exactly once.
  // ⛔⛔ MY FIRST VERSION HAD `fire` COMBINATIONAL (`inj_arm & ~arm_q`) AND THE BENCH
  //   CAUGHT IT: inj_seen pulsed ZERO times under a HELD arm, identically in BOTH -debug
  //   modes. A combinational fire is high only between inj_arm RISING and the next clock
  //   edge, so THE OVERRIDE'S DURATION DEPENDS ON WHEN THE HOST'S LEVEL HAPPENS TO RISE
  //   RELATIVE TO THE CLOCK -- the same instability the 216 machine's injection ring
  //   documents, reached by a different route. It would have read as a DEAD INJECTION
  //   rather than a timing bug.
  // ⇒ THE PULSE IS REGISTERED: the override is stable for EXACTLY ONE FULL CYCLE and lands
  //   POST-TICK, which is what that module's oracle contract specifies.
  logic arm_q, fire;
  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      arm_q <= 1'b0;
      fire  <= 1'b0;
    end else begin
      fire  <= inj_arm & ~arm_q;            // rising edge, held one cycle
      arm_q <= inj_arm;
    end
  end

  // ⚑ inj_seen tracks `fire` exactly, so it marks the SAME cycle the override is applied
  //   on. Both are now registered together -- the point is that they cannot disagree.
  always_comb inj_seen = fire;

  // ---- the override mux. Three traces in, three possibly-overridden traces out.
  logic signed [LW-1:0] ea_a, ea_b, eb_a, eb_b, ec_a, ec_b;
  always_comb ea_a = (fire && inj_sel == 2'd0) ? inj_a : a_a;
  always_comb ea_b = (fire && inj_sel == 2'd0) ? inj_b : a_b;
  always_comb eb_a = (fire && inj_sel == 2'd1) ? inj_a : b_a;
  always_comb eb_b = (fire && inj_sel == 2'd1) ? inj_b : b_b;
  always_comb ec_a = (fire && inj_sel == 2'd2) ? inj_a : c_a;
  always_comb ec_b = (fire && inj_sel == 2'd2) ? inj_b : c_b;

  // ---- THE SAME DATAPATH. ztop is INSTANTIATED, not re-coded: a re-coded twin could drift
  //      from its base silently, and parity is the pair's whole claim.
  ztop #(.LW(LW), .JW(JW)) u_top (
      .a_a(ea_a), .a_b(ea_b),
      .b_a(eb_a), .b_b(eb_b),
      .c_a(ec_a), .c_b(ec_b),
      .j_a(j_a),  .j_b(j_b),
      .w_a(w_a),  .w_b(w_b)
  );
endmodule

`default_nettype wire
