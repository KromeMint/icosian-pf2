// =====================================================================================
// tb_zcolour.sv -- the Z[omega] colour lane against the DEFINING RELATION.
//
// ORACLE = the FULL Z[omega] product computed from omega^2 = -omega-1:
//     (a + b.omega)(c + d.omega) = (ac - bd) + (ad + bc - bd).omega
// ⛔ NOT the (-b, a-b) shortcut the DUT uses. M43: a control built from the object under
//    test is not a control. The full product IS the translation; the relabel is what is
//    being tested.
//
// PLANTED FAULTS ARE THE CARRIER'S RULES IN THE COLOUR FIELD -- the exact mistake the CO
// stopped me from making ("go to the corpus first"), now a permanent gate.
// =====================================================================================
`default_nettype none

module tb_zcolour;

  localparam int LW = 8;
  localparam int R  = 9;          // sweep limbs over [-R, R]

  logic clk = 1'b0, rst = 1'b1;
  logic signed [LW-1:0] a_in = '0, b_in = '0;
  logic amp_load = 1'b0, gauge_en = 1'b0;
  logic [1:0] step_c = 2'd0, step_d = 2'd0;

  logic [1:0] mon_a, mon_b;
  logic signed [LW-1:0] a_out, b_out, wa, wb, ca, cb;
  logic signed [2*LW:0] nrm;
  logic is_unit;

  zcolour #(.LW(LW)) dut (
      .clk(clk), .rst(rst), .a_in(a_in), .b_in(b_in), .amp_load(amp_load),
      .step_c(step_c), .step_d(step_d), .gauge_en(gauge_en),
      .mon_a(mon_a), .mon_b(mon_b), .a_out(a_out), .b_out(b_out),
      .wa(wa), .wb(wb), .ca(ca), .cb(cb), .nrm(nrm), .is_unit(is_unit)
  );

  always #5 clk = ~clk;

  // ---- the ORACLE: the full Z[omega] product, from the defining relation
  function automatic int unsigned dummy(); return 0; endfunction
  task automatic zmul(input int a, b, c, d, output int ra, rb);
    begin
      ra = a*c - b*d;
      rb = a*d + b*c - b*d;
    end
  endtask

  int sweep, m_omega, m_invol, m_norm, m_mult;
  int ctl_carrier_relabel, ctl_carrier_sigma;
  int units_found, mon_ok;
  logic ok;

  task automatic load(input int a, b);
    begin
      a_in = LW'(a); b_in = LW'(b);
      @(negedge clk); amp_load = 1'b1;
      @(negedge clk); amp_load = 1'b0;
      #1;
    end
  endtask

  initial begin
    sweep = 0; m_omega = 0; m_invol = 0; m_norm = 0; m_mult = 0;
    ctl_carrier_relabel = 0; ctl_carrier_sigma = 0; units_found = 0; mon_ok = 0;

    repeat (3) @(negedge clk);
    rst = 1'b0;
    @(negedge clk);

    for (int a = -R; a <= R; a++) begin
      for (int b = -R; b <= R; b++) begin
        automatic int ea, eb, sa, sb, na;
        load(a, b);
        sweep++;

        // x omega, against the FULL PRODUCT with (c,d) = (0,1)
        zmul(a, b, 0, 1, ea, eb);
        if (wa == LW'(ea) && wb == LW'(eb)) m_omega++;
        // PLANTED FAULT (a): the CARRIER's relabel (b, a+b) in the COLOUR field
        if (wa == LW'(b) && wb == LW'(a + b)) ctl_carrier_relabel++;

        // sigma_3 = (a-b, -b), and it must be an INVOLUTION
        sa = a - b; sb = -b;
        if (ca == LW'(sa) && cb == LW'(sb)) begin
          if ((sa - sb) == a && (-sb) == b) m_invol++;
        end
        // PLANTED FAULT (b): the CARRIER's sigma (a+b, -b) in the COLOUR field
        if (ca == LW'(a + b) && cb == LW'(-b)) ctl_carrier_sigma++;

        // the norm N = a^2 - ab + b^2
        na = a*a - a*b + b*b;
        if (nrm == (2*LW+1)'(na)) m_norm++;
        if (is_unit && na == 1) units_found++;
        if (is_unit != (na == 1)) m_norm--;      // is_unit must track N==1 exactly
      end
    end

    // ---- the norm must be MULTIPLICATIVE: N(uv) = N(u)N(v)
    for (int a = -3; a <= 3; a++)
      for (int b = -3; b <= 3; b++)
        for (int c = -3; c <= 3; c++)
          for (int d = -3; d <= 3; d++) begin
            automatic int pa, pb;
            zmul(a, b, c, d, pa, pb);
            if ((pa*pa - pa*pb + pb*pb) == (a*a - a*b + b*b) * (c*c - c*d + d*d)) m_mult++;
          end

    // ---- omega^3 == 1 : three relabels of (1,0) must return (1,0)
    begin
      automatic int x = 1, y = 0, nx, ny;
      for (int k = 0; k < 3; k++) begin
        nx = -y; ny = x - y; x = nx; y = ny;
      end
      if (x == 1 && y == 0) mon_ok++;
    end

    // ---- the GAUGE ACTION: three steps of (1,1) must return the monomial to (0,0)
    step_c = 2'd1; step_d = 2'd1;
    for (int k = 0; k < 3; k++) begin
      @(negedge clk); gauge_en = 1'b1;
      @(negedge clk); gauge_en = 1'b0;
      #1;
    end
    if (mon_a == 2'd0 && mon_b == 2'd0) mon_ok++;

    $display("=== tb_zcolour : the Z[omega] colour lane vs the DEFINING RELATION ===");
    $display("  swept limb pairs                      %0d", sweep);
    $display("  x omega == FULL Z[omega] product       %0d/%0d", m_omega, sweep);
    $display("  sigma_3 correct AND an involution      %0d/%0d", m_invol, sweep);
    $display("  norm N = a^2-ab+b^2, is_unit tracks it %0d/%0d", m_norm, sweep);
    $display("  norm MULTIPLICATIVE N(uv)=N(u)N(v)     %0d/2401", m_mult);
    $display("  units of Z[omega] found (expect 6)     %0d", units_found);
    $display("  omega^3 = 1 and gauge wraps mod 3      %0d/2", mon_ok);
    $display("  PLANTED FAULTS -- the CARRIER's rules in the COLOUR field:");
    $display("    carrier relabel (b,a+b) matched      %0d/%0d  %s", ctl_carrier_relabel, sweep,
             ctl_carrier_relabel < sweep ? "FIRES" : "*** DID NOT FIRE ***");
    $display("    carrier sigma   (a+b,-b) matched     %0d/%0d  %s", ctl_carrier_sigma, sweep,
             ctl_carrier_sigma < sweep ? "FIRES" : "*** DID NOT FIRE ***");

    ok = (m_omega == sweep) && (m_invol == sweep) && (m_norm == sweep)
      && (m_mult == 2401) && (units_found == 6) && (mon_ok == 2)
      && (ctl_carrier_relabel < sweep) && (ctl_carrier_sigma < sweep);

    // ⛔ NOT a ternary over string literals -- that coerces to an integer.
    if (ok) $display("ZC_PASS");
    else    $display("ZC_FAIL");
    $finish;
  end

endmodule

`default_nettype wire
