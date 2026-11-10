// =====================================================================================
// tb_zforce_class.sv -- exhaustive check of the w-limb force-class decode.
//
// ORACLE = ELEMENT ORDER FROM THE GROUP (force_class_vectors.vh), not force_class.vh's
// NODE_CLASS and not the DUT's own rule. M43: a control built from the object under test
// is not a control -- if this TB computed (b!=0)?3:2-|a| to check a DUT computing
// (b!=0)?3:2-|a|, it would read 120/120 for a tautological reason and could not fail.
//
// GATES ARE EXACT COUNTS, NEVER INEQUALITIES. M114: `fold_cnt >= 1` passes one run
// silently; only `fold_cnt == 2` caught a dead signal. A `>= 100` gate here would hide
// nineteen wrong nodes.
//
// THREE PLANTED FAULTS MUST FIRE. M98: a test that passes before the fix is not a test.
// If a planted fault does not fire, I have a ritual, not a test, and the run says so.
// =====================================================================================
`default_nettype none

module tb_zforce_class;

  `include "force_class_vectors.vh"

  logic signed [2:0] a, b;
  logic        [1:0] cls;
  logic signed [17:0] rho_a, rho_b;
  logic              class_valid;

  zforce_class #(.LW(3)) dut (
      .w_a(a), .w_b(b), .cls(cls),
      .rho_a(rho_a), .rho_b(rho_b), .class_valid(class_valid)
  );

  // The same decode written independently as the three PLANTED FAULTS. These are NOT the
  // oracle -- they are deliberately-wrong rules whose disagreement count must be nonzero.
  function automatic logic [1:0] f_guard_inverted(logic signed [2:0] aa, bb);
    logic [1:0] m;
    m = aa[2] ? 2'(-aa) : 2'(aa);
    return (bb == '0) ? 2'd3 : (2'd2 - m);
  endfunction
  function automatic logic [1:0] f_abs_not_two_minus(logic signed [2:0] aa, bb);
    logic [1:0] m;
    m = aa[2] ? 2'(-aa) : 2'(aa);
    return (bb != '0) ? 2'd3 : m;
  endfunction
  function automatic logic [1:0] f_ignore_b(logic signed [2:0] aa, bb);
    logic [1:0] m;
    m = aa[2] ? 2'(-aa) : 2'(aa);
    return (2'd2 - m);
  endfunction

  int match, valid_cnt;
  int census [0:3];
  int ctl_guard, ctl_absnm, ctl_ignb;
  logic ok;

  initial begin
    match = 0; valid_cnt = 0;
    ctl_guard = 0; ctl_absnm = 0; ctl_ignb = 0;
    for (int c = 0; c < 4; c++) census[c] = 0;

    for (int i = 0; i < FCV_N; i++) begin
      a = FCV_A[i];
      b = FCV_B[i];
      #1;
      if (cls == FCV_CLS[i])  match++;
      if (class_valid)        valid_cnt++;
      census[cls]++;
      // a planted fault "fires" on a node when it DISAGREES with the oracle
      if (f_guard_inverted(a, b)     != FCV_CLS[i]) ctl_guard++;
      if (f_abs_not_two_minus(a, b)  != FCV_CLS[i]) ctl_absnm++;
      if (f_ignore_b(a, b)           != FCV_CLS[i]) ctl_ignb++;
    end

    $display("=== tb_zforce_class : oracle = element order from the GROUP ===");
    $display("  class match        %0d/%0d", match, FCV_N);
    $display("  class_valid high   %0d/%0d", valid_cnt, FCV_N);
    $display("  census             {0:%0d, 1:%0d, 2:%0d, 3:%0d}  expected {0:2, 1:40, 2:30, 3:48}",
             census[0], census[1], census[2], census[3]);
    $display("  PLANTED FAULTS (disagreements with the oracle; 0 would mean a dead test):");
    $display("    guard inverted           %0d/%0d  %s", ctl_guard, FCV_N,
             ctl_guard  > 0 ? "FIRES" : "*** DID NOT FIRE ***");
    $display("    |a| for 2-|a|            %0d/%0d  %s", ctl_absnm, FCV_N,
             ctl_absnm  > 0 ? "FIRES" : "*** DID NOT FIRE ***");
    $display("    b ignored entirely       %0d/%0d  %s", ctl_ignb, FCV_N,
             ctl_ignb   > 0 ? "FIRES" : "*** DID NOT FIRE ***");

    // OUT-OF-PLATE control: (a,b) = (2,1) occurs on NO node of the plate. This is the only
    // reader class_valid has, and M114's rule is that an unobserved output is removable.
    a = 3'sd2; b = 3'sd1; #1;
    $display("  OUT-OF-PLATE limb (a,b)=(2,1): class_valid=%0b  (must be 0)", class_valid);

    ok = (match     == FCV_N)
      && (valid_cnt == FCV_N)
      && (census[0] == 2) && (census[1] == 40) && (census[2] == 30) && (census[3] == 48)
      && (ctl_guard > 0) && (ctl_absnm > 0) && (ctl_ignb > 0)
      && (class_valid == 1'b0);

    // ⛔ NOT `$display(ok ? "ZFC_PASS" : "ZFC_FAIL")`. A ternary over string literals
    //    coerces them to an integer: the first run printed ` 6504960788430672723` and the
    //    verdict token a harness greps for DID NOT EXIST. Separate statements.
    if (ok) $display("ZFC_PASS");
    else    $display("ZFC_FAIL");
    $finish;
  end

endmodule

`default_nettype wire
