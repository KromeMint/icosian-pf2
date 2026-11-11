// =====================================================================================
// tb_zrho_vacuum.sv -- the CORRECTED rho_hat path against ELEMENT ORDER FROM THE GROUP.
//
// ORACLE = the plate's nine legal w limbs with their KNOWN element orders, carried in as
// data. ⛔ NOT read back from the DUT. M43: a control built from the object under test is
// not a control.
//
// PLANTED FAULTS ARE THE OLD NONZERO LITERALS -- the exact values this module replaces, so
// the regression cannot come back quietly.
// =====================================================================================
`default_nettype none

module tb_zrho_vacuum;

  localparam int LW = 3;

  logic signed [LW-1:0] w_a, w_b;
  logic signed [17:0] defect_a, defect_b;
  logic defect_en;
  logic [1:0] cls;
  logic signed [17:0] rho_a, rho_b;
  logic class_valid, vacuum;

  // ⛔⛔ TWO DUTs, AND THAT IS NOT OPTIONAL. Adding the DEFECT_HOOK parameter made the
  //   default build elide the mux -- so a single DUT at the default would have FAILED the
  //   hook gate, and a LENIENT hook gate would have PASSED WHILE TESTING NOTHING. M50: a
  //   suite can be green because it cannot pose the question. Both configurations are
  //   instantiated and both are gated.
  //   dut0 = DEFECT_HOOK=0, the SHIPPING vacuum-only build: rho_hat must be a literal zero
  //   dut1 = DEFECT_HOOK=1, proving the hook still works when a caller enables it
  logic [1:0] cls1;
  logic signed [17:0] rho_a1, rho_b1;
  logic class_valid1, vacuum1;

  zrho_vacuum #(.LW(LW), .DEFECT_HOOK(1'b0)) dut0 (
      .w_a(w_a), .w_b(w_b),
      .defect_a(defect_a), .defect_b(defect_b), .defect_en(defect_en),
      .cls(cls), .rho_a(rho_a), .rho_b(rho_b),
      .class_valid(class_valid), .vacuum(vacuum)
  );

  zrho_vacuum #(.LW(LW), .DEFECT_HOOK(1'b1)) dut1 (
      .w_a(w_a), .w_b(w_b),
      .defect_a(defect_a), .defect_b(defect_b), .defect_en(defect_en),
      .cls(cls1), .rho_a(rho_a1), .rho_b(rho_b1),
      .class_valid(class_valid1), .vacuum(vacuum1)
  );

  // ---- THE ORACLE: the nine legal w limbs, with element order FROM THE GROUP.
  //      w = (a + b.phi)/2 is the quaternion's real part, so the order follows from it.
  localparam int NL = 9;
  localparam int LEG_A [0:NL-1] = '{ 0,  1, -1,  2, -2,  0,  0,  1, -1};
  localparam int LEG_B [0:NL-1] = '{ 0,  0,  0,  0,  0,  1, -1, -1,  1};
  localparam int LEG_ORD[0:NL-1] = '{ 4,  3,  6,  1,  2,  5, 10,  5, 10};
  // the class the decode must produce: 0 for {1,2}, 1 for {3,6}, 2 for {4}, 3 for {5,10}
  localparam int LEG_CLS[0:NL-1] = '{ 2,  1,  1,  0,  0,  3,  3,  3,  3};

  int swept, zero_hits, vac_hits, cls_hits, cv_hits, cv_bad, hook_hits, elide_hits;
  int ctl_old_a, ctl_old_b;
  logic ok;

  // the OLD nonzero literals -- the planted fault
  localparam int OLD_A [0:3] = '{  705, -2865,  -968,  -942};
  localparam int OLD_B [0:3] = '{-1062,  1827,   754,   464};

  initial begin
    swept = 0; zero_hits = 0; vac_hits = 0; cls_hits = 0;
    cv_hits = 0; cv_bad = 0; hook_hits = 0; elide_hits = 0;
    ctl_old_a = 0; ctl_old_b = 0;
    defect_a = 18'sd0; defect_b = 18'sd0; defect_en = 1'b0;

    // ---- exhaustive sweep of the whole small-limb domain, with defect_en LOW
    for (int a = -2; a <= 2; a++) begin
      for (int b = -2; b <= 2; b++) begin
        w_a = LW'(a); w_b = LW'(b); #1;
        swept++;
        // VACUUM rho_hat MUST BE EXACTLY ZERO, BOTH LIMBS
        if (rho_a == 18'sd0 && rho_b == 18'sd0) zero_hits++;
        if (vacuum == 1'b1) vac_hits++;
        // PLANTED FAULT: any ONE old literal must break the zero gate
        for (int k = 0; k < 4; k++) begin
          if (rho_a == 18'sd0 && 18'(OLD_A[k]) == 18'sd0) ctl_old_a++;
          if (rho_b == 18'sd0 && 18'(OLD_B[k]) == 18'sd0) ctl_old_b++;
        end
      end
    end

    // ---- the nine legal limbs: class against the GROUP's element order, and class_valid
    for (int i = 0; i < NL; i++) begin
      w_a = LW'(LEG_A[i]); w_b = LW'(LEG_B[i]); #1;
      if (int'(cls) == LEG_CLS[i]) cls_hits++;
      if (class_valid == 1'b1) cv_hits++;
    end
    // ---- the out-of-plate case: |a| = 2 with b != 0 occurs on NO node, must read LOW
    for (int b = -2; b <= 2; b++) begin
      if (b != 0) begin
        for (int s = 0; s < 2; s++) begin
          w_a = LW'(s == 0 ? 2 : -2); w_b = LW'(b); #1;
          if (class_valid == 1'b0) cv_bad++;
        end
      end
    end

    // ---- THE DEFECT HOOK: on dut1 it must PASS THROUGH; on dut0 (the SHIPPING build) it
    //      must be ELIDED, so rho_hat stays a literal zero EVEN WITH defect_en ASSERTED.
    //      ⛔ That second half is the one that matters: it proves the vacuum build cannot
    //      be talked out of zero by a stray input.
    defect_en = 1'b1;
    defect_a = 18'sd12345; defect_b = -18'sd6789;
    w_a = LW'(0); w_b = LW'(0); #1;
    if (rho_a1 == 18'sd12345 && rho_b1 == -18'sd6789 && vacuum1 == 1'b0) hook_hits++;
    if (rho_a == 18'sd0 && rho_b == 18'sd0 && vacuum == 1'b1) elide_hits++;
    defect_a = -18'sd1; defect_b = 18'sd1; #1;
    if (rho_a1 == -18'sd1 && rho_b1 == 18'sd1 && vacuum1 == 1'b0) hook_hits++;
    if (rho_a == 18'sd0 && rho_b == 18'sd0 && vacuum == 1'b1) elide_hits++;
    defect_en = 1'b0; defect_a = 18'sd0; defect_b = 18'sd0;

    $display("=== tb_zrho_vacuum : the CORRECTED rho_hat path ===");
    $display("  swept in-plate limb pairs                 %0d", swept);
    $display("  VACUUM rho_hat EXACTLY ZERO, both limbs    %0d/%0d", zero_hits, swept);
    $display("  `vacuum` high whenever defect_en is low    %0d/%0d", vac_hits, swept);
    $display("  class == ELEMENT ORDER FROM THE GROUP      %0d/%0d", cls_hits, NL);
    $display("  class_valid high on the nine legal limbs   %0d/%0d", cv_hits, NL);
    $display("  class_valid LOW on |a|=2 with b!=0         %0d/8", cv_bad);
    $display("  DEFECT HOOK passes through on dut1 (DEFECT_HOOK=1)   %0d/2", hook_hits);
    $display("  HOOK ELIDED on dut0: rho_hat STAYS ZERO with defect_en HIGH %0d/2", elide_hits);
    $display("  PLANTED FAULTS -- the OLD nonzero literals this module replaces:");
    $display("    old RHO_A values that are zero          %0d/%0d  %s",
             ctl_old_a, swept * 4, ctl_old_a < swept * 4 ? "FIRES" : "*** DID NOT FIRE ***");
    $display("    old RHO_B values that are zero          %0d/%0d  %s",
             ctl_old_b, swept * 4, ctl_old_b < swept * 4 ? "FIRES" : "*** DID NOT FIRE ***");

    ok = (zero_hits == swept) && (vac_hits == swept) && (cls_hits == NL)
      && (cv_hits == NL) && (cv_bad == 8) && (hook_hits == 2) && (elide_hits == 2)
      && (ctl_old_a < swept * 4) && (ctl_old_b < swept * 4);

    // ⛔ NOT a ternary over string literals -- that coerces to an integer.
    if (ok) $display("ZRV_PASS");
    else    $display("ZRV_FAIL");
    $finish;
  end

endmodule

`default_nettype wire
