// zcasc3.sv -- GENERATED. |z|^-3 = zeta^3, THE CASCADE, AT THE WIDTH THE PHYSICS ASKS.
//
//   THE INPUT IS ALREADY THERE. The found form gives |z| = 1 - e cos E with no square
//   root (verified 2.22e-16), so x := 1 - |z| = e cos E is ONE SUBTRACT off the pair
//   form's arms. No harmonic extraction, no invariant-plane projection.
//
//   (1-x)^-3 = SUM C(n+2,2) x^n -- the TRIANGULARS, which are zeta cubed. Field eqs
//   285 defines zeta^(r) = 1/(1-(phi/2)^r) as 'the closed form of every nested
//   geometric tower in the corpus', WITH variants for other decays. Here the decay is
//   x. The CUBE is forced: Lambda = 2pi/3 is the metric sector, g6 has rotation-order
//   3, and the order-3 class carries metric gravity (field eqs 247). An inverse-CUBE
//   force asks for the THIRD power of a tower, and that power has triangular coeffs.
//   Coefficients come from a TWO-TERM ADD RECURRENCE t_n = t_(n-1) + (n+1).
//
//   ⛔ WIDTH IS SET BY THE PHYSICS, NOT BY A FORMULA. |x| <= e <= 0.2056, so the
//      terms taper. MEASURED: S=20 clears the bar it must beat (the np.polyfit fit's
//      6.428e-04) at every planetary eccentricity, with terms needing 19 bits. The
//      earlier zrad3 used S=24 and 47-bit products -- sized for a GENERAL mantissa,
//      not one bounded by the eccentricity -- and cost 9,932 LUT for it.
`default_nettype none
module zcasc3 #(parameter int W = 22, parameter int S = 20) (
    input  var logic signed [W-1:0] x,        // 1 - |z| = e cos E, S fraction bits
    output var logic signed [W-1:0] inv3
);
  logic signed [21:0] p0;        // x^0, term ~2^-21
  logic signed [21:0] p1;        // x^1, term ~2^-21
  logic signed [21:0] p2;        // x^2, term ~2^-20
  logic signed [19:0] p3;        // x^3, term ~2^-18
  logic signed [17:0] p4;        // x^4, term ~2^-16
  logic signed [15:0] p5;        // x^5, term ~2^-14
  logic signed [14:0] p6;        // x^6, term ~2^-13
  logic signed [12:0] p7;        // x^7, term ~2^-11
  logic signed [10:0] p8;        // x^8, term ~2^-9
  logic signed [8:0] p9;        // x^9, term ~2^-7
  logic signed [6:0] p10;        // x^10, term ~2^-5
  logic signed [4:0] p11;        // x^11, term ~2^-3
  logic signed [3:0] p12;        // x^12, term ~2^-2
  logic signed [43:0] pr1;
  logic signed [43:0] pr2;
  logic signed [43:0] pr3;
  logic signed [41:0] pr4;
  logic signed [39:0] pr5;
  logic signed [37:0] pr6;
  logic signed [36:0] pr7;
  logic signed [34:0] pr8;
  logic signed [32:0] pr9;
  logic signed [30:0] pr10;
  logic signed [28:0] pr11;
  logic signed [26:0] pr12;
  logic signed [W-1:0] acc [0:12];
  always_comb begin
    p0 = 22'sd1 <<< S;
    pr1 = $signed(p0) * $signed(x);
    p1  = 22'(pr1 >>> S);
    pr2 = $signed(p1) * $signed(x);
    p2  = 22'(pr2 >>> S);
    pr3 = $signed(p2) * $signed(x);
    p3  = 20'(pr3 >>> S);
    pr4 = $signed(p3) * $signed(x);
    p4  = 18'(pr4 >>> S);
    pr5 = $signed(p4) * $signed(x);
    p5  = 16'(pr5 >>> S);
    pr6 = $signed(p5) * $signed(x);
    p6  = 15'(pr6 >>> S);
    pr7 = $signed(p6) * $signed(x);
    p7  = 13'(pr7 >>> S);
    pr8 = $signed(p7) * $signed(x);
    p8  = 11'(pr8 >>> S);
    pr9 = $signed(p8) * $signed(x);
    p9  = 9'(pr9 >>> S);
    pr10 = $signed(p9) * $signed(x);
    p10  = 7'(pr10 >>> S);
    pr11 = $signed(p10) * $signed(x);
    p11  = 5'(pr11 >>> S);
    pr12 = $signed(p11) * $signed(x);
    p12  = 4'(pr12 >>> S);
    acc[0] = 22'($signed(p0));
    acc[1] = acc[0] + 22'($signed(p1) * 3);   // C(1+2,2) = 3
    acc[2] = acc[1] + 22'($signed(p2) * 6);   // C(2+2,2) = 6
    acc[3] = acc[2] + 22'($signed(p3) * 10);   // C(3+2,2) = 10
    acc[4] = acc[3] + 22'($signed(p4) * 15);   // C(4+2,2) = 15
    acc[5] = acc[4] + 22'($signed(p5) * 21);   // C(5+2,2) = 21
    acc[6] = acc[5] + 22'($signed(p6) * 28);   // C(6+2,2) = 28
    acc[7] = acc[6] + 22'($signed(p7) * 36);   // C(7+2,2) = 36
    acc[8] = acc[7] + 22'($signed(p8) * 45);   // C(8+2,2) = 45
    acc[9] = acc[8] + 22'($signed(p9) * 55);   // C(9+2,2) = 55
    acc[10] = acc[9] + 22'($signed(p10) * 66);   // C(10+2,2) = 66
    acc[11] = acc[10] + 22'($signed(p11) * 78);   // C(11+2,2) = 78
    acc[12] = acc[11] + 22'($signed(p12) * 91);   // C(12+2,2) = 91
    inv3 = acc[12];
  end
endmodule
`default_nettype wire
