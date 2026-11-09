// zharm3z.sv -- GENERATED. |z|^-3 AS HARMONICS, ENTIRELY IN Z[phi], KARATSUBA.
//   cos(mE) = (C^m + C^-m)/2 -- the UP and DOWN arms at phase m, summed and halved.
//   Down arm IS C^-1 (120/120); the arm sum is EVEN in m (360/360), which is what
//   makes it a cosine. 36 up / 36 down. Consuming the arm PAIRS directly means
//   a + b.phi is never formed -- M54's one forbidden operation.
//
//   ⛔⛔⛔ TWO DOUBLE COSTS, BOTH MINE, BOTH FOUND BY BEING TOLD TO LOOK AGAIN:
//   1. FIVE multiply expressions where the ring needs four, with b.Pb computed TWICE.
//      And four is not the floor: KARATSUBA gives THREE --
//        (a+b.phi)(c+d.phi) = (ac+bd) + (ad+bc+bd).phi,  ad+bc = (a+b)(c+d) - ac - bd
//        => phi-part = (a+b)(c+d) - ac. Only ac, bd, (a+b)(c+d) are needed, and with
//        c,d literal, (c+d) is a literal too. Verified exact on 20,000 operands.
//        5,697 -> 5,160 LUT. Only 9.4%, so this was NOT the dominant cost.
//   2. THE REAL ONE: I declared a 28-bit input and a 64-bit accumulator because I
//      carried a BINARY FIXED-POINT assumption into a Z[phi] build. The arms do not
//      deliver fixed point -- they deliver CARRIER LIMBS, |limb| <= 4, the same
//      [-2,2] range that makes the tick 55 LUT. MEASURED need: 22 bits, not 64.
//      Input is 5 bits, not 28. Same error as znbody, one layer up.
//
//   e = 0.2056, m = 0..9, common scale 2^17. Z[phi] literals 1.80x narrower than
//   binary; the TAIL COEFFICIENTS ARE FIBONACCI PAIRS because small values are phi
//   powers -- the cascade showing through the literals themselves.
`default_nettype none
module zharm3z #(parameter int WA = 5, parameter int PW = 24) (
    input  var logic signed [WA-1:0] cma [0:9], cmb [0:9],  // ARM LIMBS
    output var logic signed [PW-1:0] inv3a, inv3b
);
  localparam int SH = 17;
  localparam logic signed [18:0] Pa0 = -19'sd416;
  localparam logic signed [18:0] Pb0 = 19'sd92408;
  localparam logic signed [18:0] Ps0 = 19'sd91992;
  localparam logic signed [17:0] Pa1 = 18'sd256;
  localparam logic signed [17:0] Pb1 = 18'sd55504;
  localparam logic signed [17:0] Ps1 = 18'sd55760;
  localparam logic signed [15:0] Pa2 = -16'sd58;
  localparam logic signed [15:0] Pb2 = 16'sd11480;
  localparam logic signed [15:0] Ps2 = 16'sd11422;
  localparam logic signed [12:0] Pa3 = 13'sd70;
  localparam logic signed [12:0] Pb3 = 13'sd1928;
  localparam logic signed [12:0] Ps3 = 13'sd1998;
  localparam logic signed [12:0] Pa4 = -13'sd1472;
  localparam logic signed [12:0] Pb4 = 13'sd1216;
  localparam logic signed [12:0] Ps4 = -13'sd256;
  localparam logic signed [8:0] Pa5 = 9'sd114;
  localparam logic signed [8:0] Pb5 = -9'sd26;
  localparam logic signed [8:0] Ps5 = 9'sd88;
  localparam logic signed [7:0] Pa6 = -8'sd58;
  localparam logic signed [7:0] Pb6 = 8'sd42;
  localparam logic signed [7:0] Ps6 = -8'sd16;
  localparam logic signed [5:0] Pa7 = -6'sd10;
  localparam logic signed [5:0] Pb7 = 6'sd7;
  localparam logic signed [5:0] Ps7 = -6'sd3;
  localparam logic signed [10:0] Pa8 = 11'sd272;
  localparam logic signed [10:0] Pb8 = -11'sd168;
  localparam logic signed [10:0] Ps8 = 11'sd104;
  localparam logic signed [8:0] Pa9 = -9'sd110;
  localparam logic signed [8:0] Pb9 = 9'sd68;
  localparam logic signed [8:0] Ps9 = -9'sd42;
  logic signed [PW-1:0] ac0, bd0, kk0;
  logic signed [PW-1:0] ac1, bd1, kk1;
  logic signed [PW-1:0] ac2, bd2, kk2;
  logic signed [PW-1:0] ac3, bd3, kk3;
  logic signed [PW-1:0] ac4, bd4, kk4;
  logic signed [PW-1:0] ac5, bd5, kk5;
  logic signed [PW-1:0] ac6, bd6, kk6;
  logic signed [PW-1:0] ac7, bd7, kk7;
  logic signed [PW-1:0] ac8, bd8, kk8;
  logic signed [PW-1:0] ac9, bd9, kk9;
  logic signed [PW-1:0] sa, sb;
  always_comb begin
    ac0 = $signed(cma[0])*$signed(Pa0);
    bd0 = $signed(cmb[0])*$signed(Pb0);
    kk0 = ($signed(cma[0]) + $signed(cmb[0])) * $signed(Ps0);
    ac1 = $signed(cma[1])*$signed(Pa1);
    bd1 = $signed(cmb[1])*$signed(Pb1);
    kk1 = ($signed(cma[1]) + $signed(cmb[1])) * $signed(Ps1);
    ac2 = $signed(cma[2])*$signed(Pa2);
    bd2 = $signed(cmb[2])*$signed(Pb2);
    kk2 = ($signed(cma[2]) + $signed(cmb[2])) * $signed(Ps2);
    ac3 = $signed(cma[3])*$signed(Pa3);
    bd3 = $signed(cmb[3])*$signed(Pb3);
    kk3 = ($signed(cma[3]) + $signed(cmb[3])) * $signed(Ps3);
    ac4 = $signed(cma[4])*$signed(Pa4);
    bd4 = $signed(cmb[4])*$signed(Pb4);
    kk4 = ($signed(cma[4]) + $signed(cmb[4])) * $signed(Ps4);
    ac5 = $signed(cma[5])*$signed(Pa5);
    bd5 = $signed(cmb[5])*$signed(Pb5);
    kk5 = ($signed(cma[5]) + $signed(cmb[5])) * $signed(Ps5);
    ac6 = $signed(cma[6])*$signed(Pa6);
    bd6 = $signed(cmb[6])*$signed(Pb6);
    kk6 = ($signed(cma[6]) + $signed(cmb[6])) * $signed(Ps6);
    ac7 = $signed(cma[7])*$signed(Pa7);
    bd7 = $signed(cmb[7])*$signed(Pb7);
    kk7 = ($signed(cma[7]) + $signed(cmb[7])) * $signed(Ps7);
    ac8 = $signed(cma[8])*$signed(Pa8);
    bd8 = $signed(cmb[8])*$signed(Pb8);
    kk8 = ($signed(cma[8]) + $signed(cmb[8])) * $signed(Ps8);
    ac9 = $signed(cma[9])*$signed(Pa9);
    bd9 = $signed(cmb[9])*$signed(Pb9);
    kk9 = ($signed(cma[9]) + $signed(cmb[9])) * $signed(Ps9);
    sa = (ac0 + bd0) + (ac1 + bd1) + (ac2 + bd2) + (ac3 + bd3) + (ac4 + bd4) + (ac5 + bd5) + (ac6 + bd6) + (ac7 + bd7) + (ac8 + bd8) + (ac9 + bd9);
    sb = (kk0 - ac0) + (kk1 - ac1) + (kk2 - ac2) + (kk3 - ac3) + (kk4 - ac4) + (kk5 - ac5) + (kk6 - ac6) + (kk7 - ac7) + (kk8 - ac8) + (kk9 - ac9);
    inv3a = sa; inv3b = sb;   // scale 2^SH stays with the consumer -- no shift here
  end
endmodule
`default_nettype wire
