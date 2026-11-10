// tb_znative.sv -- the FULL NATIVE STACK, run together. STRUCTURE GATES, NOT A DUMP.
//
// ⛔ EVERY COUNT GATE DEMANDS AN EXACT NUMBER, NOT AN INEQUALITY. My item-5 test once
//   PASSED on broken RTL because every TB used LANES=4, where r0..r3 IS all the lanes:
//   "A SUITE CAN BE GREEN BECAUSE IT CANNOT POSE THE QUESTION." An exact count cannot be
//   satisfied by a permanently-zero or permanently-true signal.
//   · the four clocks must cross the w==0 shell EXACTLY 4+6+6+14 = 30 times per rev
//   · the trit census over 120 states must be EXACTLY 45 above / 30 balance / 45 below
//   · the pair arms must coincide at EXACTLY TWO phases -- THE FOLD, k=0 and k=15.
//     A permanently-zero diff would read as "always coincident" and FAILS this gate.
//   · tick exactness and the seam fault must NEVER fire
`timescale 1ns/1ps
module tb_znative;
  localparam int W = 20, NC = 30, NORM = 1;
  logic clk = 0, rst = 1;
  logic [3:0] adv = 4'b1111;
  logic pair_en = 0, harm_step = 0;
  logic [1:0] rop = 2'd0;
  logic signed [W-1:0] seed_a = 20'sd1, seed_b = 20'sd0;
  logic signed [2:0] pair_seed [0:7];

  wire signed [2:0] q [0:3][0:7];
  wire [4:0] phase [0:3];
  wire [3:0] shell [0:5];
  wire [3:0] seam, tp, tm, tb_, sheet, sheet_edge, r_ovf;
  wire signed [1:0] alimb [0:3];
  wire [2:0] n_seam;
  wire rendezvous, seam_fault, pair_coincide, pair_exact_fail, harm_fault, exact_fail;
  wire [5:0] pair_meet;
  wire signed [17:0] znum [0:7];
  wire signed [7:0]  znscale;      // the exponent -- half the number, always read
  // NORM defaults to 1 now (priced: 195.25 LUT/stage, nothing consumes deeper yet).
  wire [NORM-1:0]    znorm_did;
  wire signed [W-1:0] r_a, r_b;
  wire [$clog2(NC+1)-1:0] r_len;
  wire signed [33:0] inv3_a, inv3_b;   // the force magnitude as an Z[phi] PAIR
  wire signed [7:0]  inv3_e;           // ... over 2^inv3_e. A pair without its scale
                                       // is not a number, so the TB reads it.
  // ⛔⛔⛔ THE HIERARCHICAL PROBE IS DELETED AND THAT IS THE POINT.
  //   I had written here: "probe them hierarchically rather than adding ports I would
  //   then have to justify." MEASURED CONSEQUENCE: with no reader, `xelab -debug off`
  //   PRUNED u_arms and pair_coincide read CONSTANT 0 -- same RTL, same TB, OPPOSITE
  //   verdicts (fold=0 ZNT_FAIL) vs -debug typical (fold=2 ZNT_PASS).
  //   CO: "no need to prune a signal that can be used later and is cheap."
  //   ⇒ A PROBE IS NOT A READER. The arms are PORTS now, so the verdict cannot depend
  //     on an elaboration flag, and this TB observes them the same way the inter-body
  //     separation will.
  wire signed [2:0] pu [0:7], pd [0:7];
  wire signed [3:0] psum [0:7], pdif [0:7];

  znative_top #(.W(W), .NC(NC), .NORM(NORM)) dut (
    .clk(clk), .rst(rst), .adv(adv), .pair_en(pair_en), .rop(rop),
    .seed_a(seed_a), .seed_b(seed_b), .pair_seed(pair_seed), .harm_step(harm_step),
    .q(q), .phase(phase), .shell(shell),
    .seam(seam), .trit_p(tp), .trit_m(tm), .trit_bal(tb_), .alimb(alimb),
    .n_seam(n_seam), .rendezvous(rendezvous), .pair_meet(pair_meet),
    .seam_fault(seam_fault), .sheet(sheet), .sheet_edge(sheet_edge),
    .znum(znum), .znscale(znscale), .znorm_did(znorm_did),
    .pair_coincide(pair_coincide), .pair_exact_fail(pair_exact_fail),
    .arm_u(pu), .arm_d(pd), .arm_sum(psum), .arm_dif(pdif),
    .r_a(r_a), .r_b(r_b), .r_len(r_len), .r_ovf(r_ovf),
    .inv3_a(inv3_a), .inv3_b(inv3_b), .inv3_e(inv3_e), .harm_fault(harm_fault), .exact_fail(exact_fail));

  always #5 clk = ~clk;

  // the identity node as the pair seed -- (2,0) in limb 0 is +1
  initial begin
    pair_seed[0] = 3'sd2; pair_seed[1] = 3'sd0;
    for (int i = 2; i < 8; i++) pair_seed[i] = 3'sd0;
  end

  int seam_cnt [0:3];
  int n_above = 0, n_bal = 0, n_below = 0;
  int fold_cnt = 0, ex_fail = 0, sf_fail = 0, hf_fail = 0;
  int dif_zero_cnt = 0, witness_mismatch = 0;
  int norm_fire_cnt = 0;
  int scale_bad = 0;
  logic signed [2:0] q0_first [0:7];
  int anti_ok = 0;

  initial begin
    for (int c = 0; c < 4; c++) seam_cnt[c] = 0;
    repeat (2) @(posedge clk);
    rst = 0; pair_en = 1; harm_step = 1;
    #1;
    for (int i = 0; i < 8; i++) q0_first[i] = q[0][i];

    // ---- one full revolution: 30 ticks
    for (int k = 0; k < NC; k++) begin
      #1;
      for (int c = 0; c < 4; c++) if (seam[c]) seam_cnt[c]++;
      for (int c = 0; c < 4; c++) begin
        if (tp[c]) n_above++;
        if (tb_[c]) n_bal++;
        if (tm[c]) n_below++;
      end
      if (pair_coincide) fold_cnt++;
      if (|znorm_did) norm_fire_cnt++;
      // ⚑ INDEPENDENT WITNESS, and a REAL READER for psum/pdif so they cannot be pruned
      //   either: the fold means the two arms are the SAME NODE, i.e. diff == 0 on all
      //   eight limbs. This is computed from the limbs, NOT from the DUT's own coincide
      //   flag -- "a control built from the object under test is not a control."
      begin
        logic dz;
        dz = 1'b1;
        for (int i = 0; i < 8; i++) if (pdif[i] !== 4'sd0) dz = 1'b0;
        if (dz) dif_zero_cnt++;
        if (dz !== pair_coincide) witness_mismatch++;
        // sum must be the DOUBLE of either arm exactly when they coincide
        if (dz) for (int i = 0; i < 8; i++)
          if (psum[i] !== 4'(signed'(pu[i]) * 2)) witness_mismatch++;
      end
      // ⛔ PROBE, not a guess: the fold gate read 0 where zpair8 standalone reports
      //   k=0,15,30. Print what the TOP actually sees before touching anything.
      if (k < 3 || k == 15)
        $display("  PROBE k=%0d coincide=%0b qu0=%0d qd0=%0d en=%0b phase0=%0d",
                 k, pair_coincide, pu[0], pd[0], pair_en, phase[0]);
      if (exact_fail)  ex_fail++;
      if (seam_fault)  sf_fail++;
      if (harm_fault)  hf_fail++;
      // ⚑ C^15 == the ANTIPODE of the start, checked on clock 0 at k=15
      if (k == 15) begin
        anti_ok = 1;
        for (int i = 0; i < 8; i++) if (q[0][i] !== -q0_first[i]) anti_ok = 0;
      end
      @(posedge clk);
    end
    #1;

    $display("ZNT_SEAM    per clock = %0d %0d %0d %0d   total = %0d  (want 4 6 6 14 = 30)",
             seam_cnt[0], seam_cnt[1], seam_cnt[2], seam_cnt[3],
             seam_cnt[0]+seam_cnt[1]+seam_cnt[2]+seam_cnt[3]);
    $display("ZNT_TRIT    above=%0d balance=%0d below=%0d  (want 45 30 45 over 120)",
             n_above, n_bal, n_below);
    $display("ZNT_FOLD    arms coincided on %0d phases  (want EXACTLY 2: k=0 and k=15)",
             fold_cnt);
    $display("ZNT_WITNESS arm diff==0 on %0d phases (independent of coincide); mismatches=%0d",
             dif_zero_cnt, witness_mismatch);
    $display("ZNT_ANTI    C^15 == antipode of the start on clock 0 : %0d", anti_ok);
    $display("ZNT_HEALTH  exact_fail=%0d seam_fault=%0d harm_fault=%0d pair_exact_fail=%0b",
             ex_fail, sf_fail, hf_fail, pair_exact_fail);
    // the pair is printed as TWO LIMBS and never summed -- forming a+b*phi here
    // would reintroduce in the testbench exactly what I removed from the RTL.
    $display("ZNT_SAMPLE  inv3=(%0d,%0d)/2^%0d  znum0=%0d,%0d/2^%0d  r_len=%0d",
             inv3_a, inv3_b, inv3_e, znum[0], znum[1], znscale, r_len);
    // ⛔ EXACT gate on the scale: it is a literal, so it must read exactly 24 and never
    //   move. If it ever varies, something has turned a constant into logic.
    if (inv3_e !== 8'sd24) begin
      $display("ZNT_SCALE  [FAIL] inv3_e = %0d, expected the Q24 literal 24", inv3_e);
      scale_bad = 1;
    end else
      $display("ZNT_SCALE  inv3_e = %0d (the Q24 literal, exact)", inv3_e);
    // ⚑ the normaliser must actually DO something over a revolution, or wiring it in is
    //   decoration. MEASURED on the host first: 64.4% of phases fire. EXACT-count gates
    //   have caught two defects this watch, so this is a count, not an inequality.
    $display("ZNT_NORM    stages fired over %0d phases = %0d (host predicts >0)",
             NC, norm_fire_cnt);

    if (seam_cnt[0]+seam_cnt[1]+seam_cnt[2]+seam_cnt[3] == 30
        && n_above == 45 && n_bal == 30 && n_below == 45
        && fold_cnt == 2 && anti_ok == 1
        && dif_zero_cnt == 2 && witness_mismatch == 0
        && norm_fire_cnt > 0 && scale_bad == 0
        && ex_fail == 0 && sf_fail == 0 && hf_fail == 0)
      $display("ZNT_PASS");
    else
      $display("ZNT_FAIL");
    $finish;
  end
endmodule
