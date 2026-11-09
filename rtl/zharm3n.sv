// zharm3n.sv -- GENERATED. THE HARMONIC INVERSE CUBE AS SHIFT-ADDS.
//   Same mathematics as zharm3, same coefficients, same accuracy -- but every literal
//   multiply is expanded into SIGNED-DIGIT shift-adds instead of a binary array.
//
//   A literal multiply costs about one add per NONZERO DIGIT. Non-adjacent form uses
//   digits in {-1,0,+1} with no two adjacent nonzero, which is minimal weight:
//     binary popcount across the ten coefficients : 82
//     NAF weight                                  : 54   (1.52x fewer)
//   B1 = 11,528,109 is the worst: 17 ones, 9 signed digits.
//   ⚑ This is 'adds and shifts' BY CONSTRUCTION -- the work order's actual test --
//     rather than 0 DSP with a multiplier array hiding in the LUTs.
`default_nettype none
module zharm3n #(parameter int W = 28, parameter int S = 24) (
    input  var logic signed [W-1:0] cm [0:9],
    output var logic signed [W-1:0] inv3
);
  localparam int PW = 2*W+8;
  logic signed [PW-1:0] t0;
  logic signed [PW-1:0] t1;
  logic signed [PW-1:0] t2;
  logic signed [PW-1:0] t3;
  logic signed [PW-1:0] t4;
  logic signed [PW-1:0] t5;
  logic signed [PW-1:0] t6;
  logic signed [PW-1:0] t7;
  logic signed [PW-1:0] t8;
  logic signed [PW-1:0] t9;
  logic signed [PW-1:0] acc;
  always_comb begin
    // B0 = 19,085,220 -> 9 signed digits
    t0 = (PW'($signed(cm[0])) <<< 2) + (PW'($signed(cm[0])) <<< 5) - (PW'($signed(cm[0])) <<< 7) - (PW'($signed(cm[0])) <<< 11) + (PW'($signed(cm[0])) <<< 14) - (PW'($signed(cm[0])) <<< 16) + (PW'($signed(cm[0])) <<< 18) + (PW'($signed(cm[0])) <<< 21) + (PW'($signed(cm[0])) <<< 24);
    // B1 = 11,528,109 -> 9 signed digits
    t1 = (PW'($signed(cm[1])) <<< 0) - (PW'($signed(cm[1])) <<< 2) - (PW'($signed(cm[1])) <<< 4) - (PW'($signed(cm[1])) <<< 6) + (PW'($signed(cm[1])) <<< 11) - (PW'($signed(cm[1])) <<< 13) - (PW'($signed(cm[1])) <<< 20) - (PW'($signed(cm[1])) <<< 22) + (PW'($signed(cm[1])) <<< 24);
    // B2 = 2,370,179 -> 8 signed digits
    t2 = - (PW'($signed(cm[2])) <<< 0) + (PW'($signed(cm[2])) <<< 2) + (PW'($signed(cm[2])) <<< 7) + (PW'($signed(cm[2])) <<< 9) + (PW'($signed(cm[2])) <<< 11) + (PW'($signed(cm[2])) <<< 13) + (PW'($signed(cm[2])) <<< 18) + (PW'($signed(cm[2])) <<< 21);
    // B3 = 408,264 -> 7 signed digits
    t3 = (PW'($signed(cm[3])) <<< 3) - (PW'($signed(cm[3])) <<< 6) - (PW'($signed(cm[3])) <<< 8) - (PW'($signed(cm[3])) <<< 10) + (PW'($signed(cm[3])) <<< 14) - (PW'($signed(cm[3])) <<< 17) + (PW'($signed(cm[3])) <<< 19);
    // B4 = 63,428 -> 4 signed digits
    t4 = (PW'($signed(cm[4])) <<< 2) - (PW'($signed(cm[4])) <<< 6) - (PW'($signed(cm[4])) <<< 11) + (PW'($signed(cm[4])) <<< 16);
    // B5 = 9,207 -> 4 signed digits
    t5 = - (PW'($signed(cm[5])) <<< 0) - (PW'($signed(cm[5])) <<< 3) + (PW'($signed(cm[5])) <<< 10) + (PW'($signed(cm[5])) <<< 13);
    // B6 = 1,274 -> 4 signed digits
    t6 = (PW'($signed(cm[6])) <<< 1) - (PW'($signed(cm[6])) <<< 3) + (PW'($signed(cm[6])) <<< 8) + (PW'($signed(cm[6])) <<< 10);
    // B7 = 170 -> 4 signed digits
    t7 = (PW'($signed(cm[7])) <<< 1) + (PW'($signed(cm[7])) <<< 3) + (PW'($signed(cm[7])) <<< 5) + (PW'($signed(cm[7])) <<< 7);
    // B8 = 22 -> 3 signed digits
    t8 = - (PW'($signed(cm[8])) <<< 1) - (PW'($signed(cm[8])) <<< 3) + (PW'($signed(cm[8])) <<< 5);
    // B9 = 3 -> 2 signed digits
    t9 = - (PW'($signed(cm[9])) <<< 0) + (PW'($signed(cm[9])) <<< 2);
    acc = t0 + t1 + t2 + t3 + t4 + t5 + t6 + t7 + t8 + t9;
    inv3 = W'(acc >>> S);
  end
endmodule
`default_nettype wire
