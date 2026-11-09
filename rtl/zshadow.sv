// zshadow.sv -- GENERATED. THE ORTHOGONAL SHADOW, AS A TOP PAIR.
//
//   Every node has EXACTLY 30 orthogonal partners (min=max over all 120), and
//   orthogonality is a LEFT-TRANSLATE of one fixed set: q _|_ p <=> conj(q).p in H30,
//   measured 14,400/14,400. H30 IS the w==0 equator -- identical sets.
//
//   The SHADOW of a pair is which of the NINE shells it occupies -- Re(conj(q1).q2)
//   is a CLASS FUNCTION, so it takes nine values over all 14,400 ordered pairs, with
//   census 120/1440/2400/1440/3600/1440/2400/1440/120. Shell 4 is the orthogonal one
//   and it is the LARGEST at 3,600 -- a quarter of all pairs are orthogonal.
//
//   TOP PAIR: 36 up and 36 down. The up arm reads the state as the tick leaves it;
//   the down arm reads the conjugated state. conj IS the inverse on the carrier
//   (every node unit, |q|^2 = (4,0), 120/120) so the down arm is the same netlist
//   with negated vector limbs -- M52's 'one netlist twice'.
//
//   ⛔ THE WEIGHTS ARE A KNOB, NOT A RESULT. W_SHELL below is a per-shell gain with
//      NO derivation behind it yet. It is exposed so the shadow can be TESTED as a
//      control input against real data -- whether it carries anything is UNMEASURED.
//      Shipping it with a claim attached would be the fit error again.
//   ⛔ The 9-entry select is the DATUM CHOOSING ITS OWN CLASS, not an address decode:
//      the shell is computed from the pair, not looked up from a name.
`default_nettype none
module zshadow #(parameter int WG = 12) (
    input  var logic signed [2:0] qa [0:7],   // body A, tick-tree limb order
    input  var logic signed [2:0] qb [0:7],   // body B
    input  var logic signed [WG-1:0] W_SHELL [0:8],   // THE KNOB, per shell
    output var logic [3:0] shell_up, shell_dn,
    output var logic signed [WG-1:0] gain_up, gain_dn,
    output var logic       orthogonal        // this pair sits in shell 4
);
  logic signed [2:0] a1 [0:3], b1 [0:3], a2 [0:3], b2 [0:3];
  logic signed [2:0] ca1 [0:3], cb1 [0:3];   // the conjugate: negate vector limbs
  logic signed [3:0] cu_a, cu_b, cd_a, cd_b;
  always_comb for (int i=0;i<4;i++) begin
    a1[i] = qa[2*i];  b1[i] = qa[2*i+1];
    a2[i] = qb[2*i];  b2[i] = qb[2*i+1];
    ca1[i] = (i==0) ? qa[0] : -qa[2*i];
    cb1[i] = (i==0) ? qa[1] : -qa[2*i+1];
  end
  zdot u_up (.q1a(a1),.q1b(b1),.q2a(a2),.q2b(b2),.ca(cu_a),.cb(cu_b),.shell(shell_up));
  zdot u_dn (.q1a(ca1),.q1b(cb1),.q2a(a2),.q2b(b2),.ca(cd_a),.cb(cd_b),.shell(shell_dn));
  always_comb begin
    gain_up    = (shell_up < 4'd9) ? W_SHELL[shell_up] : '0;
    gain_dn    = (shell_dn < 4'd9) ? W_SHELL[shell_dn] : '0;
    orthogonal = (shell_up == 4'd4);
  end
endmodule
`default_nettype wire
