// zsep.sv -- THE INTER-BODY SEPARATION. zdot's consumer, named "NOT BUILT YET" in
// gen_zdot.py's own header since the day zdot was written.
//
//   r_i = rho_i * n_i,   n_i a carrier NODE,   rho_i = (a_i, b_i) / 2^e_i
//
//   |d|^2 = rho1^2 + rho2^2 - 2*rho1*rho2*(n1.n2)
//         = (rho1 - rho2)^2 + rho1*rho2*(4 - dot)/2          <- completing the square
//
// ⚑⚑⚑ THE SPLIT IS THE POINT, AND IT IS WHAT I GOT WRONG IN M112. I wrote: "no lattice
//   trick removes a dot product between two runtime vectors -- that is the physics, not my
//   arithmetic," and built a 42-DSP binary multiplier array. The truth is SPLIT:
//     · the AMPLITUDE product is IRREDUCIBLE -- two runtime Z[phi] multiplies, below.
//     · the GEOMETRY product is FREE -- a 9-way select of tiny literals.
//   gen_zdot.py's header already said exactly this: "9-valued dots TIMES AMPLITUDE
//   PRODUCTS -- the geometry is discrete and free, the amplitudes carry the continuum."
//   I had read it. I am not going to overclaim in the other direction either: TWO runtime
//   multiplies remain and no lattice fact removes them.
//
// ⚑ MEASURED over all 120x120 = 14,400 ordered node pairs: the dot Re(conj(q1) q2) takes
//   EXACTLY NINE values, census 120/1440/2400/1440/3600/1440/2400/1440/120, limbs in
//   {0,+-2,+-4}, antisymmetric about 0. Normalising by 4 (self-dot (4,0) -> +1, antipode
//   -> -1), the nine values of (4 - dot)/2 are all TINY INTEGER PAIRS:
//       dot (-4, 0)  -> (4, 0)     <- ANTIPODE:   |d|^2 = (rho1+rho2)^2
//       dot ( 0,-2)  -> (2, 1)
//       dot (-2, 0)  -> (3, 0)
//       dot ( 2,-2)  -> (1, 1)
//       dot ( 0, 0)  -> (2, 0)     <- ORTHOGONAL: |d|^2 = rho1^2 + rho2^2
//       dot (-2, 2)  -> (3,-1)
//       dot ( 2, 0)  -> (1, 0)
//       dot ( 0, 2)  -> (2,-1)
//       dot ( 4, 0)  -> (0, 0)     <- COLLINEAR:  |d|^2 = (rho1-rho2)^2 EXACTLY
//
// ⛔⛔⛔ I FIRST WROTE THESE ROWS AS "shell 0 .. shell 8" IN THAT ORDER AND IT WAS
//   BACKWARDS: zdot reports shell=0 for the COLLINEAR pair and shell=8 for the ANTIPODE.
//   MEASURED in tb_zsep, not reasoned.
// ⚑⚑ AND THE MISLABEL COULD NOT CAUSE A BUG, BECAUSE ga/gb ARE COMPUTED FROM ca/cb --
//   THE DOT'S OWN LIMBS -- AND NOT FROM A 9-ENTRY TABLE INDEXED BY `shell`. Had I built
//   that table, the antipode and collinear cases would have been SWAPPED in silicon.
//   That is "THE DATUM IS ITS OWN ADDRESS" paying off in a measurable way: an index
//   invites exactly this error and a computed value cannot carry it. The shell numbers
//   are deliberately absent above now -- they are zdot's business, not this module's.
//
// ⇒ every factor above is a sum of at most two shifted copies. ZERO multiplies.
//
// ⛔ THE NINE LITERALS ARE NOT THE FORBIDDEN PHASE->VALUE TABLE. `shell` is not a counter
//   and not a name I assigned: it IS the dot, computed from the limbs by zdot in place.
//   The datum is its own address. A phase->value table can be wrong for a state the
//   counter never visits; this cannot, because all 14,400 pairs land in the nine and the
//   testbench checks precisely that. If this is ever indexed by anything OTHER than
//   zdot's own output, it HAS become the forbidden table.
//
// ⛔ ZERO CONTROL, BUILT IN STRUCTURALLY RATHER THAN ARRANGED: the COLLINEAR dot (4,0)
//   gives factor (0,0), so |d|^2 = (rho1-rho2)^2 exactly, with no special case anywhere in
//   the datapath; and with rho1 == rho2 it is EXACTLY ZERO. The ANTIPODAL dot (-4,0) gives
//   factor (4,0) and (rho1+rho2)^2. Both are closed forms and both are gates in tb_zsep.
//   ⚑ Note these are stated by their DOT VALUE, not by a shell number -- see above for why.
//
// ⛔ NO DIVIDE HERE. 1/|d| and 1/|d|^3 are zharmrec's job; I am not smuggling a divide in.
`default_nettype none

module zsep #(
    parameter int WL = 3,     // carrier limb bits (the nodes)
    parameter int W  = 24     // amplitude limb bits
) (
    // the two bodies: a carrier NODE each, and an amplitude as (pair)/2^e
    input  var logic signed [WL-1:0] n1a [0:3], n1b [0:3],
    input  var logic signed [WL-1:0] n2a [0:3], n2b [0:3],
    input  var logic signed [W-1:0]  r1a, r1b,
    input  var logic signed [W-1:0]  r2a, r2b,
    input  var logic signed [7:0]    e1, e2,        // dyadic exponents

    // |d|^2 as (pair)/2^esep
    output var logic signed [W-1:0]  d2a, d2b,
    output var logic signed [7:0]    esep,
    output var logic [3:0]           shell,         // which of the nine, from zdot
    // ⚑ intermediates EXPORTED: an unobserved output is a REMOVABLE output (the -debug
    //   hazard), and "which term dominates" is the first question anyone asks here.
    output var logic signed [W-1:0]  sq_a, sq_b,    // (rho1 - rho2)^2
    output var logic signed [W-1:0]  cr_a, cr_b,    // rho1 * rho2
    // ⚑⚑⚑ THE FOLD. CO: "it doesn't bound it folds."
    //   M119 measured that upward alignment overflows at an exponent mismatch of 12 and I
    //   called the spread "the binding constraint on the whole arithmetic". WRONG.
    //   MEASURED, exact integers, |d|^2 full vs with the FAR body DROPPED ENTIRELY:
    //     spread  4 -> 3.891e-03      spread 16 -> 2.328e-10
    //     spread  8 -> 1.526e-05      spread 24 -> 3.553e-15
    //     spread 12 -> 5.960e-08      spread 30 -> 0.000e+00 exactly
    //   The difference falls as 2^(-2m). zsep OVERFLOWS at mismatch 12, and at mismatch 12
    //   the far body contributes 5.96e-08 of the answer. THE TWO COINCIDE: the term I was
    //   overflowing in order to represent is the term that has already left the result.
    //   And 5.96e-08 is BELOW the amplitudes' own floor (s 1.2e-07..3.4e-07 M115;
    //   a 3.1e-08..1.5e-07 M119), so the fold is not an approximation I chose.
    // ⇒ THE THRESHOLD IS NOT A FREE PARAMETER. It is where the two MEASURED limits meet:
    //   overflow begins at W/2 and the dropped term passes under the floor at W/2.
    // ⚑ The MATH collapses to |d|^2 -> rho_near^2: one product instead of two.
    // ⛔ BUT NOT THE NETLIST. Both golden_mul instances are still instantiated; the far
    //   body is fed ZERO, so u_cr multiplies by zero rather than being removed. The
    //   fold buys CORRECTNESS and removes the overflow -- it does NOT buy area, and I
    //   am saying so rather than letting "one multiply instead of two" imply a LUT
    //   saving I have not measured.
    // ⛔ AND IT USES THE EXPONENT AS A MAGNITUDE PROXY. That is only valid if the limb
    //   pairs are normalised to a comparable range -- golden_norm's job. If a caller
    //   hands in a fine exponent with tiny limbs, the fold keeps the WRONG body. The
    //   dependency is real and it is not enforced here.
    output var logic                 folded,        // which path produced the answer
    output var logic                 ovf
);

  // ---------------------------------------------------------------- the geometry, FREE
  logic signed [3:0] ca, cb;
  zdot #(.WL(WL), .WD(4)) u_dot (
      .q1a(n1a), .q1b(n1b), .q2a(n2a), .q2b(n2b),
      .ca(ca), .cb(cb), .shell(shell));

  // (4 - dot)/2, as a 9-way select of literal pairs. Derived from the dot's own limbs,
  // not from a table indexed by anything else: ga = (4 - ca)/2, gb = -cb/2, and both are
  // exact because every dot limb is EVEN (measured: limbs in {0,+-2,+-4}).
  // ⛔ computing it from ca/cb rather than from `shell` is deliberate -- it keeps the
  //   datum its own address instead of routing through an index.
  logic signed [3:0] ga, gb;
  logic              geo_odd;                      // a limb was ODD => impossible
  always_comb begin
    ga      = (4 - ca) >>> 1;
    gb      = (-cb)    >>> 1;
    geo_odd = ca[0] | cb[0];                       // must never fire
  end

  // ---------------------------------------------------------------- the amplitudes
  // rho1 - rho2 requires a COMMON exponent. Align to the larger (finer) one by shifting
  // the coarser amplitude UP, so no bits are discarded.
  // ⛔ shifting the FINER one DOWN would throw away exactly the bits golden_norm just
  //   worked to expose. Align upward or not at all.
  // ⛔ THE FOLD THRESHOLD, DERIVED NOT CHOSEN: W/2. Above it the dropped term is under
  //   the representation's own floor AND the alignment shift would overflow -- the same
  //   number, which is why it is not a tunable.
  localparam int FOLD = W / 2;

  logic signed [7:0]   ecommon, espread;
  logic signed [W-1:0] a1, b1, a2, b2;
  always_comb begin
    espread = (e1 > e2) ? (e1 - e2) : (e2 - e1);
    folded  = (espread >= 8'(FOLD));
    ecommon = (e1 > e2) ? e1 : e2;
    // ⚑ WHEN FOLDED, THE FAR BODY IS NOT ALIGNED AT ALL -- it is simply absent. That is
    //   what removes the overflow: there is no wide shift to overflow.
    if (folded) begin
      // keep the NEARER body (the larger value = the finer exponent is NOT the larger
      // value; compare at a common scale by comparing which has the SMALLER exponent).
      if (e1 < e2) begin
        a1 = r1a;        b1 = r1b;        a2 = '0; b2 = '0;
      end else begin
        a1 = r2a;        b1 = r2b;        a2 = '0; b2 = '0;
      end
    end else begin
      a1 = r1a <<< (ecommon - e1);  b1 = r1b <<< (ecommon - e1);
      a2 = r2a <<< (ecommon - e2);  b2 = r2b <<< (ecommon - e2);
    end
  end

  logic signed [W-1:0] da, db;
  always_comb begin
    da = a1 - a2;
    db = b1 - b2;
  end

  // ⛔ TWO RUNTIME Z[phi] MULTIPLIES, AND THEY ARE IRREDUCIBLE. golden_mul is the CO's
  //   module, instantiated UNMODIFIED. MEASURED cost: 7,351 LUT / 704 CARRY8 EACH, versus
  //   golden_mul_cp's 0 LUT for a literal. That is the price of two runtime amplitudes and
  //   no lattice fact removes it. I am stating it rather than discovering it later.
  logic ovf_sq, ovf_cr;
  golden_mul #(.W(W)) u_sq (.a(da),  .b(db),  .c(da),  .d(db),
                            .ya(sq_a), .yb(sq_b), .ovf(ovf_sq));   // (rho1-rho2)^2
  golden_mul #(.W(W)) u_cr (.a(a1),  .b(b1),  .c(a2),  .d(b2),
                            .ya(cr_a), .yb(cr_b), .ovf(ovf_cr));   // rho1 * rho2

  // ---------------------------------------------- cross * geometry: SHIFTS AND ADDS ONLY
  // (cr_a + cr_b*phi) * (ga + gb*phi)
  //   = (cr_a*ga + cr_b*gb) + (cr_a*gb + cr_b*ga + cr_b*gb)*phi
  // Every g limb is in {-1,0,1,2,3,4}, so each product is at most two shifted copies.
  // ⛔ NO `*` ANYWHERE BELOW. If a `*` ever appears here the geometry has stopped being
  //   free and the module has lost its reason to exist.
  function automatic logic signed [W-1:0] mulsmall(logic signed [W-1:0] x,
                                                   logic signed [3:0]   k);
    case (k)
      4'sd0 : mulsmall =  '0;
      4'sd1 : mulsmall =  x;
      -4'sd1: mulsmall = -x;
      4'sd2 : mulsmall =  (x <<< 1);
      -4'sd2: mulsmall = -(x <<< 1);
      4'sd3 : mulsmall =  (x <<< 1) + x;
      -4'sd3: mulsmall = -((x <<< 1) + x);
      4'sd4 : mulsmall =  (x <<< 2);
      -4'sd4: mulsmall = -(x <<< 2);
      default: mulsmall = '0;
    endcase
  endfunction

  logic signed [W-1:0] ta, tb;
  always_comb begin
    ta = mulsmall(cr_a, ga) + mulsmall(cr_b, gb);
    tb = mulsmall(cr_a, gb) + mulsmall(cr_b, ga) + mulsmall(cr_b, gb);
  end

  // ---------------------------------------------------------------- sum and scale
  // Both terms are products of two amplitudes, so both sit at 2^(2*ecommon). The exponent
  // is an ADD -- that is the whole point of carrying it.
  always_comb begin
    d2a  = sq_a + ta;
    d2b  = sq_b + tb;
    // ⚑ when folded the kept body sits at ITS OWN exponent, not the common one
    esep = folded ? 8'(2 * ((e1 < e2) ? e1 : e2)) : 8'(2 * ecommon);
    ovf  = ovf_sq | ovf_cr | geo_odd;
  end

endmodule
`default_nettype wire
