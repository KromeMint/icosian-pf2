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
  localparam int W = 20, NC = 30;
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
  wire signed [W-1:0] r_a, r_b;
  wire [$clog2(NC+1)-1:0] r_len;
  wire signed [33:0] inv3;
  // ⛔ the arm limbs are INSIDE the top; probe them hierarchically rather than
  //   adding ports I would then have to justify. xsim resolves dut.u_arms.*
  wire signed [2:0] pu [0:7], pd [0:7];
  generate for (genvar g=0; g<8; g++) begin
    assign pu[g] = dut.u_arms.qu[g];
    assign pd[g] = dut.u_arms.qd[g];
  end endgenerate

  znative_top #(.W(W), .NC(NC)) dut (
    .clk(clk), .rst(rst), .adv(adv), .pair_en(pair_en), .rop(rop),
    .seed_a(seed_a), .seed_b(seed_b), .pair_seed(pair_seed), .harm_step(harm_step),
    .q(q), .phase(phase), .shell(shell),
    .seam(seam), .trit_p(tp), .trit_m(tm), .trit_bal(tb_), .alimb(alimb),
    .n_seam(n_seam), .rendezvous(rendezvous), .pair_meet(pair_meet),
    .seam_fault(seam_fault), .sheet(sheet), .sheet_edge(sheet_edge),
    .znum(znum), .pair_coincide(pair_coincide), .pair_exact_fail(pair_exact_fail),
    .r_a(r_a), .r_b(r_b), .r_len(r_len), .r_ovf(r_ovf),
    .inv3(inv3), .harm_fault(harm_fault), .exact_fail(exact_fail));

  always #5 clk = ~clk;

  // the identity node as the pair seed -- (2,0) in limb 0 is +1
  initial begin
    pair_seed[0] = 3'sd2; pair_seed[1] = 3'sd0;
    for (int i = 2; i < 8; i++) pair_seed[i] = 3'sd0;
  end

  int seam_cnt [0:3];
  int n_above = 0, n_bal = 0, n_below = 0;
  int fold_cnt = 0, ex_fail = 0, sf_fail = 0, hf_fail = 0;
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
    $display("ZNT_ANTI    C^15 == antipode of the start on clock 0 : %0d", anti_ok);
    $display("ZNT_HEALTH  exact_fail=%0d seam_fault=%0d harm_fault=%0d pair_exact_fail=%0b",
             ex_fail, sf_fail, hf_fail, pair_exact_fail);
    $display("ZNT_SAMPLE  inv3=%0d  znum0=%0d,%0d  r_len=%0d", inv3, znum[0], znum[1], r_len);

    if (seam_cnt[0]+seam_cnt[1]+seam_cnt[2]+seam_cnt[3] == 30
        && n_above == 45 && n_bal == 30 && n_below == 45
        && fold_cnt == 2 && anti_ok == 1
        && ex_fail == 0 && sf_fail == 0 && hf_fail == 0)
      $display("ZNT_PASS");
    else
      $display("ZNT_FAIL");
    $finish;
  end
endmodule
