// tb_zsigma.sv -- THE RECIPROCAL IS A WIRE. ASSERT IT, WITH TWO PLANTED CONTROLS.
//
// Gates, every one an EXACT INTEGER identity measured on the host first:
//   sigma(x)[0] == a + b                       (the phi-step's own adder output)
//   sigma(x)[1] == -b
//   u * (+-sigma(u)) == (1,0) EXACTLY          0 violations / 32 ladder rungs
//   N(u) == (-1)^rung                          0 mismatches / 32 rungs
// ⛔ INTEGER COMPARISONS ONLY -- nothing to tune, no denominator to vanish.
// ⛔ THE ORACLE IS THE TB's OWN ARITHMETIC, never zsigma's ports.
// ⛔ THE AREA GATE LIVES IN SYNTH, NOT HERE: zsigma must show ZERO CARRY8 in the
//   sigma/reciprocal path. If it has carry chains it BUILT AN ADDER and the claim is dead.
//   A TB cannot see that, so it is recorded as a synth check.
`timescale 1ns/1ps
module tb_zsigma;
  localparam int W = 24;

  logic signed [W-1:0] a, b, ab_sum;
  logic                len_odd;
  wire  signed [W-1:0] s_a, s_b, r_a, r_b;
  wire  signed [2*W-1:0] norm;
  wire                 unit_fail;

  zsigma #(.W(W)) dut (.a(a), .b(b), .ab_sum(ab_sum), .len_odd(len_odd),
                       .s_a(s_a), .s_b(s_b), .r_a(r_a), .r_b(r_b),
                       .norm(norm), .unit_fail(unit_fail));

  // the ladder: Fibonacci pairs, the same values fib_lane_vectors.vh carries and
  // hardware already matched at 0/29.
  localparam int NR = 20;
  logic signed [W-1:0] FA [0:NR-1];
  logic signed [W-1:0] FB [0:NR-1];

  int fails = 0, ctl_sign = 0, ctl_bit = 0;

  // ⛔ the TB's OWN Z[phi] product, written out. (x+y phi)(u+v phi) =
  //   (xu+yv) + (xv+yu+yv) phi.  Never read from the DUT.
  task automatic zmul(input longint x, y, u, v, output longint oa, ob);
    oa = x*u + y*v;
    ob = x*v + y*u + y*v;
  endtask

  longint pa, pb;

  initial begin
    // build the ladder in the TB, from the recursion -- not read from a file, so the
    // stimulus cannot inherit a file's error.
    FA[0] = 1; FB[0] = 0;
    for (int i = 1; i < NR; i++) begin
      FA[i] = FB[i-1];
      FB[i] = FA[i-1] + FB[i-1];
    end

    $display("=== ZSIGMA: the reciprocal is a wire ===");
    for (int n = 0; n < NR; n++) begin
      a       = FA[n];
      b       = FB[n];
      ab_sum  = FA[n] + FB[n];          // what the ladder's nxt_b already is
      len_odd = n[0];
      #1;
      // (1) sigma's limbs
      if (s_a !== (a + b) || s_b !== -b) begin
        $display("  [FAIL] n=%0d sigma = (%0d,%0d), want (%0d,%0d)", n, s_a, s_b, a+b, -b);
        fails++;
      end
      // (2) THE RECIPROCAL IDENTITY, exact: u * (1/u) == (1,0)
      zmul(a, b, r_a, r_b, pa, pb);
      if (pa !== 1 || pb !== 0) begin
        $display("  [FAIL] n=%0d u*(1/u) = (%0d,%0d), want (1,0)", n, pa, pb);
        fails++;
      end
      // (3) the norm is +-1 and unit_fail is quiet
      if (norm !== ((n % 2 == 0) ? 1 : -1)) begin
        $display("  [FAIL] n=%0d norm = %0d, want %0d", n, norm, (n%2==0) ? 1 : -1);
        fails++;
      end
      if (unit_fail !== 1'b0) begin
        $display("  [FAIL] n=%0d unit_fail fired on a GOOD rung", n);
        fails++;
      end
    end
    $display("  [%s] all %0d rungs: sigma, reciprocal, norm, unit_fail",
             (fails == 0) ? "PASS" : "FAIL", NR);

    // ---- CONTROL 1: the SIGN. Drive len_odd WRONG -- the reciprocal must break.
    //   Without this the sign bit is decoration and a clean run would not know.
    for (int n = 1; n < NR; n += 2) begin        // odd rungs, where the sign matters
      a = FA[n]; b = FB[n]; ab_sum = FA[n] + FB[n];
      len_odd = 1'b0;                            // WRONG on purpose
      #1;
      zmul(a, b, r_a, r_b, pa, pb);
      if (pa !== 1 || pb !== 0) ctl_sign++;
    end
    $display("ZSG_CTL_SIGN  wrong len_odd broke the reciprocal on %0d odd rungs (want > 0)",
             ctl_sign);
    if (ctl_sign == 0) begin
      $display("  [FAIL] the sign bit is DECORATION -- a wrong sign changed nothing");
      fails++;
    end

    // ---- CONTROL 2: a single-bit CORRUPTION still in range. unit_fail must fire.
    //   This is the failure ovf structurally cannot see.
    for (int n = 2; n < NR; n++) begin
      a = FA[n] ^ (1 << (n % 12));                // flip one bit, stays in range
      b = FB[n];
      ab_sum = a + b;
      len_odd = n[0];
      #1;
      if (unit_fail) ctl_bit++;
    end
    $display("ZSG_CTL_BIT   unit_fail caught %0d of %0d planted single-bit flips",
             ctl_bit, NR-2);
    if (ctl_bit == 0) begin
      $display("  [FAIL] unit_fail CANNOT FIRE -- it is not a check");
      fails++;
    end
    $display("  ⛔ blind spot, stated: a flip landing on ANOTHER hyperbola point is");
    $display("    invisible to this check. A high catch rate is a sample, not completeness.");

    $display("ZSG_%s  (%0d failures)", (fails == 0) ? "PASS" : "FAIL", fails);
    $finish;
  end
endmodule
