// =====================================================================================
// tb_zforce4.sv -- all four force sectors against the DIRECT bracket.
//
// ORACLE = the host's exact Z[phi] quaternion bracket q.g - g.q (zforce4_vectors.vh).
// ⛔ NOT the fixed matrix the DUT uses. M43: a control built from the object under test is
//    not a control -- checking the matrix against itself would read 120/120 for all four
//    sectors tautologically.
//
// GATES ARE EXACT COUNTS, NEVER INEQUALITIES (M114), and the CENTRALISER sizes are
// GROUP-THEORETIC PREDICTIONS (6 / 4 / 10 / 6), not tolerances.
// =====================================================================================
`default_nettype none

module tb_zforce4;

  `include "zforce4_vectors.vh"

  logic signed [2:0] v [0:7];

  logic signed [5:0] b3 [0:5], b4 [0:5], b5 [0:5], b6 [0:5];
  logic z3, z4, z5, z6;

  zforce4 #(.LW(3), .OW(6), .SECTOR(3)) d3 (.v(v), .b(b3), .b_zero(z3));
  zforce4 #(.LW(3), .OW(6), .SECTOR(4)) d4 (.v(v), .b(b4), .b_zero(z4));
  zforce4 #(.LW(3), .OW(6), .SECTOR(5)) d5 (.v(v), .b(b5), .b_zero(z5));
  zforce4 #(.LW(3), .OW(6), .SECTOR(6)) d6 (.v(v), .b(b6), .b_zero(z6));

  int m3, m4, m5, m6;          // per-sector limb matches
  int c3, c4, c5, c6;          // per-sector centraliser counts
  int ctl_wrong, ctl_central;
  logic ok;

  initial begin
    m3 = 0; m4 = 0; m5 = 0; m6 = 0;
    c3 = 0; c4 = 0; c5 = 0; c6 = 0;
    ctl_wrong = 0; ctl_central = 0;

    for (int n = 0; n < ZF4_N; n++) begin
      for (int i = 0; i < 8; i++) v[i] = ZF4_V[n][i];
      #1;
      begin
        automatic bit e3 = 1'b1, e4 = 1'b1, e5 = 1'b1, e6 = 1'b1;
        for (int i = 0; i < 6; i++) begin
          if (b3[i] !== ZF4_B3[n][i]) e3 = 1'b0;
          if (b4[i] !== ZF4_B4[n][i]) e4 = 1'b0;
          if (b5[i] !== ZF4_B5[n][i]) e5 = 1'b0;
          if (b6[i] !== ZF4_B6[n][i]) e6 = 1'b0;
        end
        if (e3) m3++;
        if (e4) m4++;
        if (e5) m5++;
        if (e6) m6++;
      end
      if (z3) c3++;
      if (z4) c4++;
      if (z5) c5++;
      if (z6) c6++;

      // PLANTED FAULT (a): the WRONG SECTOR.
      // ⛔⛔ MY FIRST VERSION COMPARED SECTOR 6 AGAINST SECTOR 3 AND DID NOT FIRE (0/120),
      //   AND THAT NON-FIRING WAS THE FINDING, NOT A BUG: measured on the host,
      //   g6 = g3 + 2.1 -- the generators differ by a PURE SCALAR, a scalar COMMUTES WITH
      //   EVERYTHING, so [q,g6] == [q,g3] IDENTICALLY, 120/120. SECTORS 3 AND 6 ARE THE
      //   SAME FIELD. The bracket sees the Z/3 part and is BLIND to R27's Z/2 duality
      //   (g^3 = -1), which is why the EM Z/6 needs zeweak's counter and cannot come from
      //   the bracket -- and is the same fact as F13/R20's "the unique order-3 class
      //   carries BOTH colour and metric gravity".
      // ⇒ there are THREE distinct bracket fields, not four: {3 == 6}, {4}, {5}.
      //   Usable discriminating pairs, all measured: 3v5 114/120, 4v5 118/120, 4v6 114/120,
      //   5v6 114/120, 3v4 114/120. Using 6 vs 5.
      begin
        automatic bit w = 1'b1;
        for (int i = 0; i < 6; i++) if (b6[i] !== ZF4_B5[n][i]) w = 1'b0;
        if (!w) ctl_wrong++;
      end

      // ⚑ AND THE IDENTITY ITSELF IS NOW A GATE, not a surprise: sectors 3 and 6 must
      //   agree on EVERY node and EVERY limb. A build where they differed would mean the
      //   generators no longer differ by a scalar.
      begin
        automatic bit s = 1'b1;
        for (int i = 0; i < 6; i++) if (b3[i] !== b6[i]) s = 1'b0;
        if (s) ctl_central++;
      end
    end


    $display("=== tb_zforce4 : all four sectors vs the DIRECT Z[phi] bracket ===");
    $display("  SECTOR 3 strong/colour+gravity  limbs %0d/%0d   b_zero %0d (predict 6)",  m3, ZF4_N, c3);
    $display("  SECTOR 4 Clifford/spinor        limbs %0d/%0d   b_zero %0d (predict 4)",  m4, ZF4_N, c4);
    $display("  SECTOR 5 weak su(2)_L/Dirac     limbs %0d/%0d   b_zero %0d (predict 10)", m5, ZF4_N, c5);
    $display("  SECTOR 6 EM su(2)_R charge      limbs %0d/%0d   b_zero %0d (predict 6)",  m6, ZF4_N, c6);
    $display("  PLANTED FAULT (wrong sector): sector-6 output vs sector-5 expectation");
    $display("    mismatches %0d/%0d  %s", ctl_wrong, ZF4_N,
             ctl_wrong > 0 ? "FIRES" : "*** DID NOT FIRE ***");
    $display("  IDENTITY GATE: sector 3 == sector 6 (g6 = g3 + 2.1, a SCALAR)");
    $display("    agree on %0d/%0d nodes  %s", ctl_central, ZF4_N,
             ctl_central == ZF4_N ? "HOLDS" : "*** BROKEN ***");

    ok = (m3 == ZF4_N) && (m4 == ZF4_N) && (m5 == ZF4_N) && (m6 == ZF4_N)
      && (c3 == 6) && (c4 == 4) && (c5 == 10) && (c6 == 6)
      && (ctl_wrong > 0) && (ctl_central == ZF4_N);

    // ⛔ NOT a ternary over string literals -- that coerces to an integer and the verdict
    //    token a harness greps for does not exist.
    if (ok) $display("ZF4_PASS");
    else    $display("ZF4_FAIL");
    $finish;
  end

endmodule

`default_nettype wire
