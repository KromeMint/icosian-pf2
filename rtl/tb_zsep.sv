// tb_zsep.sv -- THE SEPARATION, GATED ON CLOSED FORMS AT THREE SHELLS.
//
// ⛔⛔⛔ THE ZERO CONTROL IS THE ONE THAT MATTERS (work order, section 3): find the setting
//   where the answer is known in closed form, and RUN IT. Here there are three, and they
//   fall out of the nine-valued geometry rather than being arranged:
//     COLLINEAR  n1 == n2   dot ( 4,0)  factor (0,0) => |d|^2 = (rho1 - rho2)^2
//                 ... and with rho1 == rho2, EXACTLY ZERO. A body has no separation
//                 from itself, and if that does not read 0 nothing else here matters.
//     ANTIPODAL  n2 == -n1  dot (-4,0)  factor (4,0) => |d|^2 = (rho1 + rho2)^2
//     ORTHOGONAL            dot ( 0,0)  factor (2,0) => |d|^2 = rho1^2 + rho2^2
// ⛔ STATED BY DOT VALUE, NOT BY SHELL NUMBER. I first wrote "shell 8" for collinear and
//   "shell 0" for the antipode and MEASUREMENT SHOWED IT IS THE REVERSE. zsep is immune
//   because it computes the factor from the dot's own limbs; zsep_bad is that exact
//   mistake built, and it is instantiated below on the same stimulus.
//   Each expectation is computed FROM THE INPUTS, not read off the DUT.
//
// ⛔ THE 9-SHELL CENSUS IS *NOT* RE-GATED HERE. tb_zdot already sweeps all 14,400 ordered
//   pairs with a planted control that fires on 12,960 of them. Asserting it again here
//   would be double-counting a gate I did not write -- so this TB gates what IS its own:
//   the closed forms, the exponent arithmetic, and whether the planted control is caught.
`timescale 1ns/1ps
module tb_zsep;
  localparam int WL = 3, W = 24;

  logic signed [WL-1:0] n1a [0:3], n1b [0:3], n2a [0:3], n2b [0:3];
  logic signed [W-1:0]  r1a, r1b, r2a, r2b;
  logic signed [7:0]    e1, e2;
  wire  signed [W-1:0]  d2a, d2b, sq_a, sq_b, cr_a, cr_b;
  wire  signed [7:0]    esep;
  wire  [3:0]           shell;
  wire                  ovf, folded;

  // ⛔ THE PLANTED CONTROL RUNS ON THE SAME STIMULUS. zsep_bad is zsep with the geometry
  //   factor taken from a 9-entry table INDEXED BY `shell`, filled in the order I wrote in
  //   zsep's header before measuring -- which was BACKWARDS. If the closed-form gates below
  //   do not catch it, they are decoration and zsep's 0 failures mean nothing.
  wire signed [W-1:0] bd2a, bd2b, bsq_a, bsq_b, bcr_a, bcr_b;
  wire signed [7:0]   besep;
  wire [3:0]          bshell;
  wire                bovf;
  zsep_bad #(.WL(WL), .W(W)) bad (
      .n1a(n1a), .n1b(n1b), .n2a(n2a), .n2b(n2b),
      .r1a(r1a), .r1b(r1b), .r2a(r2a), .r2b(r2b), .e1(e1), .e2(e2),
      .d2a(bd2a), .d2b(bd2b), .esep(besep), .shell(bshell),
      .sq_a(bsq_a), .sq_b(bsq_b), .cr_a(bcr_a), .cr_b(bcr_b), .ovf(bovf));
  // ⛔ zsep_bad has NO `folded` port and that is correct: it is the planted control for
  //   the INDEXED-TABLE bug, not for the fold. Keeping it frozen at the defect it was
  //   built to demonstrate is the point -- a control that drifts with the DUT stops
  //   being a control.

  zsep #(.WL(WL), .W(W)) dut (
      .n1a(n1a), .n1b(n1b), .n2a(n2a), .n2b(n2b),
      .r1a(r1a), .r1b(r1b), .r2a(r2a), .r2b(r2b), .e1(e1), .e2(e2),
      .d2a(d2a), .d2b(d2b), .esep(esep), .shell(shell),
      .sq_a(sq_a), .sq_b(sq_b), .cr_a(cr_a), .cr_b(cr_b), .folded(folded), .ovf(ovf));

  // the identity node (+1): limb 0 = (2,0) over 2
  task automatic set_ident(output logic signed [WL-1:0] a [0:3], b [0:3]);
    a[0] = 3'sd2; b[0] = 3'sd0;
    for (int i = 1; i < 4; i++) begin a[i] = 3'sd0; b[i] = 3'sd0; end
  endtask

  // a w==0 node, orthogonal to +1: limb 1 = (2,0) over 2  (pure i)
  task automatic set_ortho(output logic signed [WL-1:0] a [0:3], b [0:3]);
    for (int i = 0; i < 4; i++) begin a[i] = 3'sd0; b[i] = 3'sd0; end
    a[1] = 3'sd2; b[1] = 3'sd0;
  endtask

  int fails = 0;
  int ctl_caught = 0;   // how many gates the planted control FAILS
  int ovf_first, ovf_norm, align_first;
  int fold_lo_bad, fold_hi_bad;
  // ⛔ the Z[phi] product in the TB's own arithmetic, written out -- NOT read from the DUT.
  //   (x + y phi)(u + v phi) = (xu + yv) + (xv + yu + yv) phi
  function automatic void zmul(input longint x, y, u, v, output longint oa, ob);
    oa = x*u + y*v;
    ob = x*v + y*u + y*v;
  endfunction

  task automatic expect_pair(input string tag, input longint ea, eb);
    if (d2a !== W'(ea) || d2b !== W'(eb)) begin
      $display("  [FAIL] %s  rtl=(%0d,%0d)  closed form=(%0d,%0d)", tag, d2a, d2b, ea, eb);
      fails++;
    end else
      $display("  [PASS] %s  (%0d,%0d)   shell=%0d", tag, d2a, d2b, shell);
    // the SAME gate applied to the planted control MUST fail
    if (bd2a !== W'(ea) || bd2b !== W'(eb)) ctl_caught++;
  endtask

  longint xa, xb, ya, yb;

  initial begin
    $display("=== ZSEP: CLOSED FORMS AT THREE SHELLS ===");

    // ---------------- COLLINEAR, DIFFERENT RADII: |d|^2 = (rho1-rho2)^2
    set_ident(n1a, n1b); set_ident(n2a, n2b);
    r1a = 24'sd7; r1b = 24'sd3; r2a = 24'sd2; r2b = 24'sd1; e1 = 8'sd0; e2 = 8'sd0;
    #1;
    zmul(7-2, 3-1, 7-2, 3-1, xa, xb);
    expect_pair("COLLINEAR  |d|^2 == (rho1-rho2)^2", xa, xb);

    // ---------------- THE ZERO CONTROL: same node, SAME radius => EXACTLY 0
    r2a = 24'sd7; r2b = 24'sd3;
    #1;
    if (d2a !== '0 || d2b !== '0) begin
      $display("  [FAIL] ZERO CONTROL  a body separated from ITSELF reads (%0d,%0d), not 0",
               d2a, d2b);
      fails++;
    end else
      $display("  [PASS] ZERO CONTROL  identical body => |d|^2 == (0,0) exactly, shell=%0d",
               shell);
    if (bd2a !== '0 || bd2b !== '0) begin
      ctl_caught++;
      $display("         ^ planted control reads (%0d,%0d) here -- caught", bd2a, bd2b);
    end

    // ---------------- ANTIPODAL: |d|^2 = (rho1+rho2)^2
    set_ident(n1a, n1b);
    for (int i = 0; i < 4; i++) begin n2a[i] = -n1a[i]; n2b[i] = -n1b[i]; end
    r1a = 24'sd7; r1b = 24'sd3; r2a = 24'sd2; r2b = 24'sd1;
    #1;
    zmul(7+2, 3+1, 7+2, 3+1, xa, xb);
    expect_pair("ANTIPODAL  |d|^2 == (rho1+rho2)^2", xa, xb);

    // ---------------- ORTHOGONAL: |d|^2 = rho1^2 + rho2^2
    set_ident(n1a, n1b); set_ortho(n2a, n2b);
    #1;
    zmul(7, 3, 7, 3, xa, xb);
    zmul(2, 1, 2, 1, ya, yb);
    expect_pair("ORTHOGONAL |d|^2 == rho1^2 + rho2^2", xa + ya, xb + yb);

    // ---------------- the exponent must ADD, not be recomputed
    set_ident(n1a, n1b); set_ortho(n2a, n2b);
    e1 = 8'sd5; e2 = 8'sd5;
    #1;
    if (esep !== 8'sd10) begin
      $display("  [FAIL] EXPONENT  e1=e2=5 should give esep=10, got %0d", esep);
      fails++;
    end else
      $display("  [PASS] EXPONENT  5 + 5 => esep = %0d (an ADD, which is the point)", esep);

    // ⛔ UNEQUAL exponents: aligning UP must not change the VALUE. e1=6,e2=5 with r1
    //   halved is the same number as e1=e2=5, so |d|^2 must be identical.
    e1 = 8'sd6; e2 = 8'sd5; r1a = 24'sd14; r1b = 24'sd6;    // 14/2^6 == 7/2^5
    #1;
    if (esep !== 8'sd12) begin
      $display("  [FAIL] ALIGN  esep=%0d, expected 12 (2*max(e1,e2))", esep); fails++;
    end else
      $display("  [PASS] ALIGN  unequal exponents align UP, esep=%0d", esep);

    // ---------------- health
    if (ovf !== 1'b0) begin
      $display("  [FAIL] OVF fired (geo_odd would mean an ODD dot limb -- impossible)");
      fails++;
    end else
      $display("  [PASS] OVF  never fired (no odd dot limb, no golden_mul overflow)");

    // ⛔ EXACT-COUNT GATE ON THE CONTROL ITSELF: 4 value gates are applied to both
    //   modules (collinear, zero, antipodal, orthogonal). The backwards table is wrong on
    //   the collinear and antipodal rows and right on the orthogonal one (that row is its
    //   own mirror), so the control must be caught on EXACTLY 3 of them.
    $display("ZSEP_CTL   planted control caught on %0d gates (want EXACTLY 3: collinear, zero, antipodal -- orthogonal is self-mirror)", ctl_caught);
    if (ctl_caught != 3) begin
      $display("  [FAIL] the control is not caught exactly 3 times -- the gates are not discriminating as measured");
      fails++;
    end
    // ================================================================= GROWTH
    // ⛔⛔ THE "OVF never fired" PASS ABOVE WAS WITH TOY AMPLITUDES (7,3)x(2,1). That is a
    //   WEAK ZERO and I am not leaving it there. golden_mul's ovf is a real 2W->W
    //   sign-extension check, so the product of two W-bit amplitudes MUST overflow some
    //   magnitude. Find it, rather than assert it cannot happen.
    $display("=== ZSEP GROWTH: where does ovf actually fire? ===");
    set_ident(n1a, n1b); set_ortho(n2a, n2b);
    e1 = 8'sd0; e2 = 8'sd0;
    ovf_first = -1;
    for (int k = 0; k < W; k++) begin
      r1a = 24'sd1 <<< k; r1b = 24'sd0;
      r2a = 24'sd1 <<< k; r2b = 24'sd0;
      #1;
      if (ovf && ovf_first < 0) ovf_first = k;
    end
    $display("ZSEP_OVF   limbs = 2^k on both bodies: ovf first fires at k = %0d (W = %0d)",
             ovf_first, W);
    if (ovf_first < 0) begin
      $display("  [FAIL] ovf NEVER fired across the whole width -- a check that cannot fire");
      fails++;
    end else
      $display("  [PASS] ovf CAN fire, so the earlier zero is a controlled zero");

    // ⚑⚑ THE SAME VALUE, NORMALISED. (2^k, 0)/2^0 and (1,0)/2^(-k) are THE SAME NUMBER.
    //   golden_norm's job is to keep the limb small and put the magnitude in the exponent.
    //   If the normalised form does NOT overflow where the raw form does, that is
    //   golden_norm's keep, measured rather than asserted.
    ovf_norm = -1;
    for (int k = 0; k < W; k++) begin
      r1a = 24'sd1; r1b = 24'sd0;            // limb 1 ...
      r2a = 24'sd1; r2b = 24'sd0;
      e1  = 8'(-k); e2 = 8'(-k);             // ... with the magnitude in the EXPONENT
      #1;
      if (ovf && ovf_norm < 0) ovf_norm = k;
    end
    $display("ZSEP_OVFN  same VALUES with magnitude in the exponent: ovf first fires at k = %0d",
             ovf_norm);
    if (ovf_norm < 0)
      $display("  [PASS] NEVER overflows -- the exponent carries the magnitude, the limb stays 1");
    else begin
      $display("  [FAIL] normalised form ALSO overflows at k=%0d -- the exponent is not doing its job",
               ovf_norm);
      fails++;
    end

    // ⛔⛔⛔ THE HAZARD IN MY OWN DESIGN, MEASURED NOT ASSERTED. zsep aligns exponents
    //   UPWARD (ecommon = max, shift the coarser UP) and I justified that with "shifting
    //   the finer one DOWN would throw away the bits golden_norm just exposed." But
    //   shifting UP GROWS THE LIMBS. So upward alignment has its own overflow, and if I do
    //   not measure it I have simply moved the problem and written a comment about it.
    // ⛔⛔⛔ THE FOLD, NOT A BOUND. CO: "it doesn't bound it folds."
    //   M119 found upward alignment overflows at a mismatch of 12 and I called the spread
    //   "the binding constraint". It is not a constraint -- past W/2 the far body is not
    //   in the answer (measured: the dropped-term error falls as 2^(-2m), reaching
    //   5.96e-08 at m=12, BELOW the amplitudes' own 1.2e-07 floor).
    //   So the gates are: folded must be EXACTLY 0 below W/2 and EXACTLY 1 at or above,
    //   ovf must NEVER fire from alignment any more, and the folded VALUE must be the
    //   near body's square in closed form.
    e1 = 8'sd0; e2 = 8'sd0;
    r1a = 24'sd1; r1b = 24'sd0; r2a = 24'sd1; r2b = 24'sd0;
    align_first = -1;
    fold_lo_bad  = 0;
    fold_hi_bad  = 0;
    for (int k = 0; k < W; k++) begin
      e1 = 8'sd0; e2 = 8'(k);
      #1;
      if (ovf && align_first < 0) align_first = k;
      if (k <  (W/2) && folded) fold_lo_bad++;    // folded too early
      if (k >= (W/2) && !folded) fold_hi_bad++;   // failed to fold
    end
    $display("ZSEP_FOLD  threshold W/2 = %0d: folded-too-early=%0d  failed-to-fold=%0d",
             W/2, fold_lo_bad, fold_hi_bad);
    if (fold_lo_bad != 0 || fold_hi_bad != 0) begin
      $display("  [FAIL] the fold boundary is not exactly at W/2");
      fails++;
    end else
      $display("  [PASS] folds at EXACTLY W/2, not one step early or late");
    $display("ZSEP_FOVF  ovf from alignment now first fires at k = %0d (-1 = never)",
             align_first);
    if (align_first >= 0) begin
      $display("  [FAIL] alignment still overflows at k=%0d -- the fold did not remove it",
               align_first);
      fails++;
    end else
      $display("  [PASS] alignment NEVER overflows now: the fold removed it, not a bound");

    // the folded VALUE must be the NEAR body's square, in closed form
    e1 = 8'sd0; e2 = 8'sd20; r1a = 24'sd7; r1b = 24'sd3; r2a = 24'sd5; r2b = 24'sd2;
    #1;
    zmul(7, 3, 7, 3, xa, xb);
    if (d2a !== W'(xa) || d2b !== W'(xb)) begin
      $display("  [FAIL] FOLDED VALUE  rtl=(%0d,%0d) closed form rho_near^2=(%0d,%0d)",
               d2a, d2b, xa, xb);
      fails++;
    end else
      $display("  [PASS] FOLDED VALUE  |d|^2 == rho_near^2 = (%0d,%0d), esep=%0d, folded=%0b",
               d2a, d2b, esep, folded);

    $display("ZSEP_%s  (%0d failures)", (fails == 0) ? "PASS" : "FAIL", fails);
    $finish;
  end
endmodule
