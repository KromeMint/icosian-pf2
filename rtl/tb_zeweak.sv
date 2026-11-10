// =====================================================================================
// tb_zeweak.sv -- the electroweak grading, checked against F14's FORMULA.
//
// ORACLE = F14 as written:  Y6 = -(2t + 3w) mod 6,  t = k mod 3,  w = k mod 2.
// ⛔ NOT `k mod 6`. The two are provably identical (0 mismatches/30), and that is exactly
//    why the TB must use the FORMULA -- checking the DUT's shortcut against itself would
//    read 30/30 for a tautological reason. M43: a control built from the object under test
//    is not a control.
//
// GATES ARE EXACT COUNTS, NEVER INEQUALITIES (M114).
// =====================================================================================
`default_nettype none

module tb_zeweak;

  logic clk = 1'b0, rst = 1'b1, tick_en = 1'b0;
  logic [2:0] y6;
  logic [1:0] t;
  logic w, spinor, y6_valid;

  zeweak dut (.clk(clk), .rst(rst), .tick_en(tick_en),
              .y6(y6), .t(t), .w(w), .spinor(spinor), .y6_valid(y6_valid));

  always #5 clk = ~clk;

  // F14's formula, computed independently of the DUT. Signed arithmetic then folded.
  function automatic int unsigned f14_y6(input int unsigned k);
    int tt, ww, v;
    begin
      tt = k % 3;
      ww = k % 2;
      v  = -(2 * tt + 3 * ww);
      while (v < 0) v = v + 6;
      return v % 6;
    end
  endfunction

  // PLANTED FAULTS: counters that must NOT reproduce F14.
  function automatic int unsigned bad_mod(input int unsigned k, input int unsigned m);
    return (k % m) % 6;
  endfunction

  int match, t_match, w_match, valid_cnt;
  int census [0:5];
  int ctl4, ctl5, ctl7, ctl30;
  int y6_at_start, y6_after6, y6_after30;
  logic ok;

  initial begin
    match = 0; t_match = 0; w_match = 0; valid_cnt = 0;
    ctl4 = 0; ctl5 = 0; ctl7 = 0; ctl30 = 0;
    for (int i = 0; i < 6; i++) census[i] = 0;

    repeat (3) @(negedge clk);
    rst = 1'b0;
    @(negedge clk);
    #1;
    y6_at_start = y6;

    $display("=== tb_zeweak : F14's grading over one tick revolution ===");
    $display("   k  y6  F14  t  w  spinor  valid");

    for (int k = 0; k < 30; k++) begin
      #1;
      if (y6 == f14_y6(k))            match++;
      if (t == (y6 % 3))              t_match++;
      if (w == (y6 % 2))              w_match++;
      if (y6_valid)                   valid_cnt++;
      if (y6 <= 5)                    census[y6]++;
      if (bad_mod(k, 4)  != f14_y6(k)) ctl4++;
      if (bad_mod(k, 5)  != f14_y6(k)) ctl5++;
      if (bad_mod(k, 7)  != f14_y6(k)) ctl7++;
      if (bad_mod(k, 30) != f14_y6(k)) ctl30++;
      if (k < 8)
        $display("  %2d  %2d  %3d  %1d  %1d  %4d  %5b", k, y6, f14_y6(k), t, w, spinor, y6_valid);
      if (k == 6) y6_after6 = y6;
      @(negedge clk); tick_en = 1'b1;
      @(negedge clk); tick_en = 1'b0;
    end
    #1;
    y6_after30 = y6;

    $display("  ...");
    $display("  y6 == F14 formula      %0d/30", match);
    $display("  t  == y6 mod 3         %0d/30", t_match);
    $display("  w  == y6 mod 2         %0d/30", w_match);
    $display("  y6_valid high          %0d/30", valid_cnt);
    $display("  residue census         {0:%0d,1:%0d,2:%0d,3:%0d,4:%0d,5:%0d}  expect 5 each",
             census[0], census[1], census[2], census[3], census[4], census[5]);
    $display("  PERIOD: y6 at start %0d, after 6 ticks %0d, after 30 ticks %0d",
             y6_at_start, y6_after6, y6_after30);
    $display("  PLANTED FAULTS (mismatches vs F14; 0 would mean a dead test):");
    $display("    mod-4 counter   %0d/30  %s", ctl4, ctl4 > 0 ? "FIRES" : "*** DID NOT FIRE ***");
    $display("    mod-5 counter   %0d/30  %s", ctl5, ctl5 > 0 ? "FIRES" : "*** DID NOT FIRE ***");
    $display("    mod-7 counter   %0d/30  %s", ctl7, ctl7 > 0 ? "FIRES" : "*** DID NOT FIRE ***");
    // ⚑ THIS ONE MUST NOT FIRE, AND THAT IS RECORDED RATHER THAN READ AS A PASS:
    //   (k mod 30) mod 6 == k mod 6 identically, so a mod-30 counter is also CORRECT.
    //   It is not a dead test -- mod-30 costs 5 bits where mod-6 costs 3. A control that
    //   cannot fire because its condition is vacuous is information (M132).
    $display("    mod-30 counter  %0d/30  %s", ctl30,
             ctl30 == 0 ? "VACUOUS BY CONSTRUCTION (mod-30 is also correct, at 5 bits)"
                        : "*** UNEXPECTEDLY FIRED ***");

    ok = (match == 30) && (t_match == 30) && (w_match == 30) && (valid_cnt == 30)
      && (census[0] == 5) && (census[1] == 5) && (census[2] == 5)
      && (census[3] == 5) && (census[4] == 5) && (census[5] == 5)
      && (y6_after30 == y6_at_start) && (y6_after6 == y6_at_start)
      && (ctl4 > 0) && (ctl5 > 0) && (ctl7 > 0) && (ctl30 == 0);

    // ⛔ NOT a ternary over string literals -- that coerces to an integer and the verdict
    //    token a harness greps for does not exist.
    if (ok) $display("ZEW_PASS");
    else    $display("ZEW_FAIL");
    $finish;
  end

endmodule

`default_nettype wire
