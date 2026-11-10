// =====================================================================================
// tb_orbit_engine_z.sv -- the ZERO-TABLE engine, and the CONVENTION GATE.
//
// ORACLES, both independent of the DUT:
//   expected class = ELEMENT ORDER from the group (⛔ not zforce_class's own rule -- M43,
//                    a control built from the object under test is not a control)
//   expected orbit = the HOST's exact qmul (⛔ not the RTL's 18-add matrix)
//
// THE LOAD-BEARING GATE: ztick8's matrix admits TWELVE (g5,g6,flattening) hits with the w
// limb at v[0:1], v[2:3], v[4:5] AND v[6:7]. The convention cannot be read off the module.
// Requiring the class decode on v[0:1] to match element order 120/120 turns the declaration
// into a measurement -- a wrong flattening cannot pass, because the class is a function of
// the TRACE and no other component reproduces the [2,40,30,48] census.
//
// GATES ARE EXACT COUNTS, NEVER INEQUALITIES (M114).
// =====================================================================================
`default_nettype none

module tb_orbit_engine_z;

  `include "orbit_z_vectors.vh"

  localparam int LW = 3;
  localparam int W  = 20;

  logic clk = 1'b0, rst = 1'b1;
  logic tick_en = 1'b0, node_load = 1'b0;
  logic [1:0] rop = 2'd0;
  logic signed [W-1:0] seed_a = '0, seed_b = '0;
  logic signed [LW-1:0] node_init [0:7];

  logic signed [LW-1:0] node [0:7];
  logic tick_exact, tick_exact_sticky, r_ovf, closed, cls_valid;
  logic signed [W-1:0] r_a, r_b;
  logic [5:0] r_len;
  logic [1:0] cls;
  logic signed [17:0] rho_hat;
  logic signed [25:0] deficit;

  orbit_engine_z #(.W(W), .NC(30), .LW(LW), .FORCE_EN(1'b1)) dut (
      .clk(clk), .rst(rst), .tick_en(tick_en), .rop(rop),
      .seed_a(seed_a), .seed_b(seed_b),
      .node_init(node_init), .node_load(node_load),
      .node(node), .tick_exact(tick_exact), .tick_exact_sticky(tick_exact_sticky),
      .r_a(r_a), .r_b(r_b), .r_len(r_len), .r_ovf(r_ovf), .closed(closed),
      .cls(cls), .cls_valid(cls_valid), .rho_hat(rho_hat), .deficit(deficit)
  );

  always #5 clk = ~clk;

  int cls_match, valid_cnt, census [0:3];
  int orbit_match, exact_ticks, closed_early;
  int ctl_wrongconv;
  logic ctl_valid_lo;
  logic ok;

  task automatic load(input int n, input bit swap);
    begin
      for (int i = 0; i < 8; i++) node_init[i] = OZ_V[n][i];
      if (swap) begin
        // PLANTED FAULT (a): a WRONG CONVENTION -- w limb and y limb exchanged.
        node_init[0] = OZ_V[n][2]; node_init[1] = OZ_V[n][3];
        node_init[2] = OZ_V[n][0]; node_init[3] = OZ_V[n][1];
      end
      @(negedge clk); node_load = 1'b1;
      @(negedge clk); node_load = 1'b0;
      #1;
    end
  endtask

  initial begin
    cls_match = 0; valid_cnt = 0; orbit_match = 0; exact_ticks = 0;
    closed_early = 0; ctl_wrongconv = 0;
    for (int c = 0; c < 4; c++) census[c] = 0;

    repeat (3) @(negedge clk);
    rst = 1'b0;
    @(negedge clk);

    // ---- THE CONVENTION GATE: all 120 nodes, class from the node's own trace
    for (int n = 0; n < OZ_N; n++) begin
      load(n, 1'b0);
      if (cls == OZ_CLS[n]) cls_match++;
      if (cls_valid)        valid_cnt++;
      census[cls]++;
    end

    // ---- PLANTED FAULT (a): the same 120 with the convention broken
    for (int n = 0; n < OZ_N; n++) begin
      load(n, 1'b1);
      if (cls != OZ_CLS[n]) ctl_wrongconv++;
    end

    // ---- THE ORBIT: seed node 0, 30 ticks, compare ALL EIGHT limbs each tick
    load(0, 1'b0);
    for (int k = 1; k <= 30; k++) begin
      @(negedge clk); tick_en = 1'b1;
      @(negedge clk); tick_en = 1'b0;
      #1;
      if (tick_exact) exact_ticks++;
      begin
        automatic bit same = 1'b1;
        for (int i = 0; i < 8; i++)
          if (node[i] !== OZ_V[OZ_ORBIT[k]][i]) same = 1'b0;
        if (same) orbit_match++;
      end
      // closed must be LOW on 1..29 and HIGH at 30 -- an exact pattern, so a permanently
      // asserted `closed` fails instead of passing on the last sample.
      if (k < 30 && closed) closed_early++;
    end

    // ---- PLANTED FAULT (b): an out-of-plate limb pair occurs on NO node
    node_init[0] = 3'sd2; node_init[1] = 3'sd1;
    for (int i = 2; i < 8; i++) node_init[i] = '0;
    @(negedge clk); node_load = 1'b1;
    @(negedge clk); node_load = 1'b0;
    #1;
    ctl_valid_lo = ~cls_valid;

    $display("=== tb_orbit_engine_z : ZERO-TABLE engine ===");
    $display("  CONVENTION GATE  class match %0d/%0d   cls_valid %0d/%0d",
             cls_match, OZ_N, valid_cnt, OZ_N);
    $display("  census           {0:%0d, 1:%0d, 2:%0d, 3:%0d}  expected {0:2, 1:40, 2:30, 3:48}",
             census[0], census[1], census[2], census[3]);
    $display("  ORBIT            limb-exact ticks %0d/30   tick_exact high %0d/30",
             orbit_match, exact_ticks);
    $display("  tick_exact_sticky %0b (must be 0)   closed asserted early %0d (must be 0)   closed@30 %0b (must be 1)",
             tick_exact_sticky, closed_early, closed);
    $display("  PLANTED FAULTS (must fire):");
    $display("    wrong convention (w<->y)  %0d/%0d disagreements  %s",
             ctl_wrongconv, OZ_N, ctl_wrongconv > 0 ? "FIRES" : "*** DID NOT FIRE ***");
    $display("    out-of-plate limb (2,1)   cls_valid low: %0b  %s",
             ctl_valid_lo, ctl_valid_lo ? "FIRES" : "*** DID NOT FIRE ***");

    ok = (cls_match == OZ_N) && (valid_cnt == OZ_N)
      && (census[0] == 2) && (census[1] == 40) && (census[2] == 30) && (census[3] == 48)
      && (orbit_match == 30) && (exact_ticks == 30)
      && (tick_exact_sticky == 1'b0) && (closed_early == 0) && (closed == 1'b1)
      && (ctl_wrongconv > 0) && ctl_valid_lo;

    // ⛔ NOT a ternary over string literals -- that coerces to an integer and the verdict
    //    token a harness greps for does not exist (seen in tb_zforce_class).
    if (ok) $display("OEZ_PASS");
    else    $display("OEZ_FAIL");
    $finish;
  end

endmodule

`default_nettype wire
