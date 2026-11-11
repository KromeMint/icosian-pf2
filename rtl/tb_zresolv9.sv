// tb_zresolv9.sv -- GENERATED. THE RESIDUAL GATE.
// ⛔ CHECKS AGAINST THE OPERATOR, NOT A STORED ANSWER: (120.M).x == 1512000.s
//   A lookup cannot satisfy a residual check, so this gate cannot be memorised.
// ⛔ Runs under BOTH `xelab -debug off` AND `-debug typical`; they have given
//   OPPOSITE verdicts on identical RTL in this repo. BOTH MUST AGREE.
`default_nettype none
module tb_zresolv9;
  localparam int IW = 20, OW = 44;
  logic signed [IW-1:0] s [0:8];
  logic signed [OW-1:0] x [0:8], xb [0:8];
  zresolv9      #(.IW(IW), .OW(OW)) u_good (.s(s), .x(x));
  zresolv9_bad  #(.IW(IW), .OW(OW)) u_bad  (.s(s), .x(xb));
  // 120.M as literals, for the residual
  localparam int MI0 [0:8] = '{121, 1, 12, -108, 12, 12, 20, 20, 30};
  localparam int MI1 [0:8] = '{1, 121, 12, 12, -108, 12, 20, 20, 30};
  localparam int MI2 [0:8] = '{1, 1, 132, 12, 2, 2, 20, -30, -20};
  localparam int MI3 [0:8] = '{-9, 1, 12, 82, 12, 2, -30, 20, 30};
  localparam int MI4 [0:8] = '{1, -9, 2, 12, 82, 12, 20, -30, 30};
  localparam int MI5 [0:8] = '{1, 1, 2, 2, 12, 132, -30, 20, -20};
  localparam int MI6 [0:8] = '{1, 1, 12, -18, 12, -18, 110, 20, 0};
  localparam int MI7 [0:8] = '{1, 1, -18, 12, -18, 12, 20, 110, 0};
  localparam int MI8 [0:8] = '{1, 1, -8, 12, 12, -8, 0, 0, 110};
  integer nvec, nres, nbadfire, k, i, j;
  longint acc, want;
  initial begin
    nvec = 0; nres = 0; nbadfire = 0;
    // ---- vector 0 : unit on class 0 -- the defect seat
    s[0] = 1;
    s[1] = 0;
    s[2] = 0;
    s[3] = 0;
    s[4] = 0;
    s[5] = 0;
    s[6] = 0;
    s[7] = 0;
    s[8] = 0;
    #1;
    nvec = nvec + 1;
    for (i = 0; i < 9; i++) begin
      acc = 0;
      for (j = 0; j < 9; j++)
        acc = acc + longint'(mi_row(i, j)) * longint'(x[j]);
      want = longint'(1512000) * longint'(s[i]);
      if (acc === want) nres = nres + 1;
      else $display("RESIDUAL MISMATCH vec 0 row %0d: got %0d want %0d", i, acc, want);
    end
    for (i = 0; i < 9; i++) if (x[i] !== xb[i]) nbadfire = nbadfire + 1;
    // ---- vector 1 : ZERO SOURCE -- control: must give zero, must NOT match the defect answer
    s[0] = 0;
    s[1] = 0;
    s[2] = 0;
    s[3] = 0;
    s[4] = 0;
    s[5] = 0;
    s[6] = 0;
    s[7] = 0;
    s[8] = 0;
    #1;
    nvec = nvec + 1;
    for (i = 0; i < 9; i++) begin
      acc = 0;
      for (j = 0; j < 9; j++)
        acc = acc + longint'(mi_row(i, j)) * longint'(x[j]);
      want = longint'(1512000) * longint'(s[i]);
      if (acc === want) nres = nres + 1;
      else $display("RESIDUAL MISMATCH vec 1 row %0d: got %0d want %0d", i, acc, want);
    end
    for (i = 0; i < 9; i++) if (x[i] !== xb[i]) nbadfire = nbadfire + 1;
    // ---- vector 2 : a general signed source -- agreement is not special
    s[0] = 3;
    s[1] = -1;
    s[2] = 4;
    s[3] = -1;
    s[4] = 5;
    s[5] = -9;
    s[6] = 2;
    s[7] = 6;
    s[8] = -5;
    #1;
    nvec = nvec + 1;
    for (i = 0; i < 9; i++) begin
      acc = 0;
      for (j = 0; j < 9; j++)
        acc = acc + longint'(mi_row(i, j)) * longint'(x[j]);
      want = longint'(1512000) * longint'(s[i]);
      if (acc === want) nres = nres + 1;
      else $display("RESIDUAL MISMATCH vec 2 row %0d: got %0d want %0d", i, acc, want);
    end
    for (i = 0; i < 9; i++) if (x[i] !== xb[i]) nbadfire = nbadfire + 1;
    // ---- vector 3 : the constant -- Pi's own mode
    s[0] = 1;
    s[1] = 1;
    s[2] = 1;
    s[3] = 1;
    s[4] = 1;
    s[5] = 1;
    s[6] = 1;
    s[7] = 1;
    s[8] = 1;
    #1;
    nvec = nvec + 1;
    for (i = 0; i < 9; i++) begin
      acc = 0;
      for (j = 0; j < 9; j++)
        acc = acc + longint'(mi_row(i, j)) * longint'(x[j]);
      want = longint'(1512000) * longint'(s[i]);
      if (acc === want) nres = nres + 1;
      else $display("RESIDUAL MISMATCH vec 3 row %0d: got %0d want %0d", i, acc, want);
    end
    for (i = 0; i < 9; i++) if (x[i] !== xb[i]) nbadfire = nbadfire + 1;
    // ---- the gates. EXACT COUNTS.
    $display("ZR9 vectors %0d residual_ok %0d/36 planted_diffs %0d", nvec, nres, nbadfire);
    if (nvec !== 4) begin $display("ZR9_FAIL wrong vector count"); $finish; end
    if (nres !== 36) begin $display("ZR9_FAIL residual"); $finish; end
    if (nbadfire === 0) begin
      $display("ZR9_FAIL PLANTED FAULT DID NOT FIRE -- the gate cannot fail");
      $finish; end
    $display("ZR9_PASS residual 36/36 exact, planted fault fired %0d times", nbadfire);
    $finish;
  end
  function automatic int mi_row(input int i, input int j);
    case (i)
      0: mi_row = MI0[j];
      1: mi_row = MI1[j];
      2: mi_row = MI2[j];
      3: mi_row = MI3[j];
      4: mi_row = MI4[j];
      5: mi_row = MI5[j];
      6: mi_row = MI6[j];
      7: mi_row = MI7[j];
      8: mi_row = MI8[j];
      default: mi_row = 0;
    endcase
  endfunction
endmodule
`default_nettype wire
