// tb_zseam.sv -- GENERATED. zseam vs the EXACT outputs of zband and ztrit.
//   Expected values are the OLD MODULES' OWN 30-bit MASKS, bit by bit -- so this
//   compares the new geometry read against the thing it replaces, not against my
//   restatement of it. Plus a planted-fault copy that must differ.
`timescale 1ns/1ps
module tb_zseam;
  localparam int LW=3, NP=30;
  logic signed [LW-1:0] q [0:3][0:7];
  wire [3:0] seam, p, m, bal; wire signed [1:0] al [0:3];
  wire [2:0] ns; wire rv; wire [5:0] pm; wire flt;
  wire [3:0] seam_b, p_b, m_b, bal_b; wire signed [1:0] al_b [0:3];
  wire [2:0] ns_b; wire rv_b; wire [5:0] pm_b; wire flt_b;
  zseam     #(.LW(LW)) dut (.q(q),.seam(seam),.p(p),.m(m),.balance(bal),.alimb(al),
                            .n_seam(ns),.rendezvous(rv),.pair_meet(pm),.fault(flt));
  zseam_bad #(.LW(LW)) bad (.q(q),.seam(seam_b),.p(p_b),.m(m_b),.balance(bal_b),
                            .alimb(al_b),.n_seam(ns_b),.rendezvous(rv_b),
                            .pair_meet(pm_b),.fault(flt_b));

  localparam logic signed [LW-1:0] VQ [0:NP-1][0:31] = '{
    '{-3'sd2,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,-3'sd1,-3'sd1,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd0,-3'sd1,3'sd0,3'sd1,3'sd0,3'sd1,3'sd0},
    '{3'sd0,3'sd1,-3'sd1,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,3'sd1,3'sd0,3'sd0,3'sd1,3'sd0,3'sd1,-3'sd1,3'sd1,3'sd0,3'sd1,-3'sd1,3'sd0,3'sd1,3'sd0,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd0},
    '{-3'sd1,3'sd0,3'sd0,3'sd1,3'sd0,3'sd0,3'sd1,-3'sd1,-3'sd1,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd0,-3'sd1,3'sd0,3'sd1,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd0,-3'sd1,3'sd1,-3'sd1,3'sd0,3'sd0,-3'sd1},
    '{-3'sd1,3'sd1,3'sd0,-3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd0,-3'sd1,3'sd0,3'sd1,3'sd0,3'sd1,3'sd0,3'sd1,-3'sd1,3'sd0,-3'sd1,3'sd0,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd1,3'sd0},
    '{3'sd0,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd1,3'sd1,3'sd0,-3'sd1,3'sd0,3'sd1,3'sd0,3'sd1,3'sd0,3'sd1,3'sd0,3'sd1,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd1},
    '{-3'sd1,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,-3'sd1,-3'sd1,3'sd1,-3'sd1,3'sd0,3'sd1,-3'sd1,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd0,3'sd1,3'sd1,-3'sd1},
    '{3'sd0,3'sd1,3'sd1,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd1,3'sd0,3'sd0,3'sd1,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd1,3'sd0,3'sd1,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd0,-3'sd1,3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,-3'sd1},
    '{3'sd0,-3'sd1,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd1,-3'sd1,-3'sd1,3'sd0,3'sd1,-3'sd1,3'sd0,-3'sd1,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,-3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,-3'sd2,3'sd0,3'sd0,3'sd0},
    '{3'sd0,3'sd1,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd1,3'sd0,3'sd1,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd0,3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd2,3'sd0},
    '{3'sd0,-3'sd1,3'sd1,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd0,3'sd1,3'sd0,3'sd1,-3'sd1,3'sd0,-3'sd1,3'sd0,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd1,-3'sd1,3'sd0,3'sd1,-3'sd1,3'sd0,3'sd1,3'sd0,3'sd0},
    '{3'sd1,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd0,3'sd1,3'sd1,-3'sd1,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd0,3'sd1,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd1,3'sd0,-3'sd1},
    '{3'sd0,3'sd0,3'sd2,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd0,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd1,3'sd1,-3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd1,3'sd0,3'sd0,-3'sd1,3'sd1,-3'sd1},
    '{3'sd1,-3'sd1,3'sd0,-3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd1,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd0,-3'sd1,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd1,-3'sd1,-3'sd1,3'sd0,3'sd0,3'sd1},
    '{3'sd1,3'sd0,3'sd1,3'sd0,3'sd1,3'sd0,3'sd1,3'sd0,3'sd0,3'sd0,3'sd1,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd1,3'sd0,3'sd0,-3'sd1,3'sd1,3'sd1,3'sd0,3'sd0,3'sd1,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd1,3'sd1,3'sd0},
    '{3'sd0,-3'sd1,3'sd1,-3'sd1,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd1,-3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,-3'sd1,-3'sd1,3'sd0,-3'sd1,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd1,3'sd0,3'sd0,-3'sd1},
    '{3'sd2,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd1,3'sd1,3'sd0,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd1,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd1,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd0,-3'sd1,3'sd0},
    '{3'sd0,-3'sd1,3'sd1,3'sd0,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd0,-3'sd1,3'sd0,-3'sd1,3'sd1,-3'sd1,3'sd0,-3'sd1,3'sd1,3'sd0,-3'sd1,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd1,3'sd0},
    '{3'sd1,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd0,-3'sd1,3'sd1,3'sd1,3'sd0,-3'sd1,3'sd0,3'sd1,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,3'sd1,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd1},
    '{3'sd1,-3'sd1,3'sd0,3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd1,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd0,-3'sd1,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd1,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd0},
    '{3'sd0,3'sd0,3'sd0,-3'sd1,3'sd1,-3'sd1,-3'sd1,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd0,-3'sd1,3'sd0,-3'sd1,3'sd0,-3'sd1,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd0,-3'sd1},
    '{3'sd1,3'sd0,3'sd0,3'sd1,3'sd0,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,3'sd1,3'sd1,-3'sd1,3'sd1,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd1,3'sd0,3'sd0,-3'sd1,-3'sd1,3'sd1},
    '{3'sd0,-3'sd1,-3'sd1,3'sd0,3'sd1,-3'sd1,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd0,-3'sd1,3'sd1,-3'sd1,3'sd0,-3'sd1,3'sd0,-3'sd1,3'sd0,3'sd1,3'sd0,3'sd1,-3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,3'sd1},
    '{3'sd0,3'sd1,3'sd0,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd1,3'sd1,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd1,3'sd0,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd2,3'sd0,3'sd0,3'sd0},
    '{3'sd0,-3'sd1,-3'sd1,3'sd1,3'sd0,3'sd0,-3'sd1,3'sd0,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd0,-3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd1,3'sd0,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,-3'sd2,3'sd0},
    '{3'sd0,3'sd1,-3'sd1,3'sd0,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd1,3'sd0,3'sd0,-3'sd1,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd1,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd1,-3'sd1,3'sd1,3'sd0,-3'sd1,3'sd1,3'sd0,-3'sd1,3'sd0,3'sd0},
    '{-3'sd1,3'sd0,3'sd0,3'sd1,3'sd0,3'sd0,-3'sd1,3'sd1,3'sd0,-3'sd1,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd0,3'sd1},
    '{3'sd0,3'sd0,-3'sd2,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd1,3'sd0,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,-3'sd1,-3'sd1,3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd1},
    '{-3'sd1,3'sd1,3'sd0,3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd0,3'sd1,-3'sd1,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd0,3'sd1,3'sd0,3'sd0,3'sd1,3'sd1,-3'sd1,3'sd0,3'sd0,-3'sd1,3'sd1,3'sd1,3'sd0,3'sd0,-3'sd1},
    '{-3'sd1,3'sd0,-3'sd1,3'sd0,-3'sd1,3'sd0,-3'sd1,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd0,3'sd0,-3'sd1,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd1,-3'sd1,-3'sd1,3'sd0,3'sd0,-3'sd1,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,-3'sd1,-3'sd1,3'sd0},
    '{3'sd0,3'sd1,-3'sd1,3'sd1,3'sd0,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd1,3'sd1,3'sd0,3'sd0,3'sd0,3'sd0,3'sd1,3'sd1,3'sd0,3'sd1,3'sd0,-3'sd1,3'sd0,3'sd1,3'sd0,3'sd0,3'sd0,-3'sd1,3'sd1,-3'sd1,3'sd0,3'sd0,3'sd1}
  };
  localparam logic [3:0] E_SEAM [0:NP-1] = '{4'b0000,4'b0000,4'b1000,4'b0000,4'b0001,4'b1010,4'b0000,4'b1000,4'b1000,4'b0000,4'b0000,4'b1101,4'b1110,4'b0110,4'b1000,4'b0000,4'b0000,4'b1000,4'b0000,4'b0001,4'b1010,4'b0000,4'b1000,4'b1000,4'b0000,4'b0000,4'b1101,4'b1110,4'b0110,4'b1000};
  localparam logic [3:0] E_P    [0:NP-1] = '{4'b0000,4'b1111,4'b0000,4'b1111,4'b0000,4'b0000,4'b1111,4'b0000,4'b0111,4'b0000,4'b1111,4'b0000,4'b0000,4'b0001,4'b0000,4'b1111,4'b0000,4'b0111,4'b0000,4'b1110,4'b0101,4'b0000,4'b0111,4'b0000,4'b1111,4'b0000,4'b0010,4'b0001,4'b1000,4'b0111};
  localparam logic [3:0] E_M    [0:NP-1] = '{4'b1111,4'b0000,4'b0111,4'b0000,4'b1110,4'b0101,4'b0000,4'b0111,4'b0000,4'b1111,4'b0000,4'b0010,4'b0001,4'b1000,4'b0111,4'b0000,4'b1111,4'b0000,4'b1111,4'b0000,4'b0000,4'b1111,4'b0000,4'b0111,4'b0000,4'b1111,4'b0000,4'b0000,4'b0001,4'b0000};

  int mis=0, chk=0, ctl=0;
  initial begin
    for (int t=0;t<NP;t++) begin
      for (int c=0;c<4;c++) for (int i=0;i<8;i++) q[c][i] = VQ[t][c*8+i];
      #1;
      chk += 3;
      if (seam !== E_SEAM[t]) begin mis++;
        $display("MISMATCH_SEAM t=%0d got=%b exp=%b", t, seam, E_SEAM[t]); end
      if (p !== E_P[t]) begin mis++;
        $display("MISMATCH_P t=%0d got=%b exp=%b", t, p, E_P[t]); end
      if (m !== E_M[t]) begin mis++;
        $display("MISMATCH_M t=%0d got=%b exp=%b", t, m, E_M[t]); end
      if (bal !== (~E_P[t] & ~E_M[t])) begin mis++; $display("MISMATCH_BAL t=%0d",t); end
      if (flt !== 1'b0) begin mis++; $display("FAULT FIRED t=%0d",t); end
      if (seam_b !== E_SEAM[t] || p_b !== E_P[t] || m_b !== E_M[t]) ctl++;
    end
    $display("ZSEAM_VS_TABLES checks=%0d mismatches=%0d", chk, mis);
    $display("ZSEAM_CONTROL planted differs on %0d of %0d phases", ctl, NP);
    if (mis==0 && ctl > NP/4) $display("ZSEAM_PASS");
    else                      $display("ZSEAM_FAIL");
    $finish;
  end
endmodule
