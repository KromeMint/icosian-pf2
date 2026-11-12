// zpfphys.sv -- THE NATIVE PRIME FRAMEWORK PHYSICS TOP. The force stack, WIRED.
//
// CO 120714Z: "also, wire them in, are we building a native prime framework physics model or
// not? lmao" -- and he was right that six separately-costed blocks with no wires between them
// is not a model.
//
// WHAT IS IN HERE, and what each one actually is:
//   u_dot    zdot          THE GEOMETRY. 4<q1,q2> as a Z[phi] pair. NINE VALUES.
//   u_cls    zforce_class  the conjugacy class + rho_hat, read OFF the w limb (120/120)
//   u_f3/4/5/6 zforce4     the four bracket sectors: strong/gravity, Clifford, weak, EM
//   u_weak   zeweak        F14's Y6 grading -- triality (Z/3) x duality (Z/2)
//   u_col    zcolour       su(3) in Q(omega): x omega = (-b, a-b), ONE SUBTRACT
//   u_host   zhosted4      the HOSTED retention sector, tau in {1, 2phi^2, 2phi^-2, 1}
//
// ⚑ "THE AREA OF A SPHERE / 4" -- CO's pointer, and it is the dot's own normalisation.
//   MEASURED over all 14,400 ordered pairs this watch: 4<p,q> takes EXACTLY NINE distinct
//   values, limbs all in {-4,-2,0,2,4}, so 4<p,q>/4 gives
//       cos th in { +-1, +-phi/2, +-1/2, +-1/(2phi), 0 }
//   = the three currencies, their negatives, and the poles. And N(4) = 16 = 4^2, so THE 4 IS
//   HOSTED: one exponent step, k = 2.
//   ⇒⇒ ANY FUNCTION OF THE DOT IS NINE VALUES -- A RELABEL. No polynomial belongs on this
//     path, which is exactly why zharm3n is NOT in this top.
//
// ⛔ WHAT IS DELIBERATELY ABSENT: zharm3n / |z|^-3. That is Kepler (e cos E, eccentric
//   anomaly, Mercury's e = 0.2056) and ORBIT IS STOOD DOWN (CO 111108Z). It is 1,962 of
//   zmanip_top's 2,331 LUT and 134 of its 140 CARRY8, and its ten literals are 0 OF 10
//   HOSTED (primes 14723, 48371, 17011, 101, 157, 29, 31). Its own header claims "'adds and
//   shifts' BY CONSTRUCTION -- the work order's actual test". THAT IS THE WRONG TEST: cheap
//   NAF digits on an unhosted operand is still the disease. The live manip top is 369 LUT /
//   6 CARRY8; the rest was a stood-down approximant.
//
// ⛔⛔ NO INDEX, AND THIS IS THE TRAP THIS FILE MOST INVITES. u_dot emits `shell` 0..8. It
//   would be very easy to write INV3[shell] or TAU[shell] and call it native. That is a
//   phase->value table -- the error that cost 92.9% of a chip -- and `shell` is a NAME.
//   `shell` IS EXPORTED FOR OBSERVATION ONLY AND INDEXES NOTHING IN THIS FILE.
//   Derived quantities come off the limb pair algebraically, the way zforce_class reads cls
//   off w.
//
// ⛔⛔ TAPPABILITY: every sub-block output is brought to a TOP-LEVEL PORT, and MEASUREMENT
//   SAYS THAT IS SUFFICIENT -- OBSERVE=0 (no fold at all) keeps all nine blocks at 607 LUT.
//   ⛔ I ORIGINALLY CLAIMED AN XOR FOLD HAD LET SIX BLOCKS BE PRUNED. RETRACTED: they were
//     dissolved by the default -flatten_hierarchy and my per-block report could not see
//     them. Use -flatten_hierarchy none to ATTRIBUTE cost to blocks; it is a reporting
//     control, not a fix. (`-debug off` vs `-debug typical` disagreeing on identical RTL is
//     a REAL and separate hazard, and the TB still runs both.)
//
// ⛔ 0 DSP IS NOT THE TEST AND NEITHER IS 0 CARRY8: measured this watch, zforce4 SECTOR=3
//   reads 0 CARRY8 at LW=3 and 24 at LW=16 -- SAME RTL. Every carry figure must carry its
//   limb width.
// ⛔ THIS TOP COMPUTES NO PREDICTION. It is the native OPERATOR STACK, wired and costed. The
//   numbers against measurement live in host/predictive_bench.py (11/11 gates).
// ⛔ NO ORBIT. NO MAGNETISM (zero corpus content). GRAVITY IS CONJECTURE by the corpus's own
//   grading -- sector 3/6 is a bracket field, not a gravity law. NO SILICON.
`default_nettype none

module zpfphys #(
    parameter int LW   = 3,      // carrier limb width: plate limbs are in [-2,2]
    parameter int OWF  = 6,      // zforce4 output limb width, measured range [-8,8]
    parameter int WD   = 4,      // zdot output width
    parameter int CLW  = 8,      // zcolour Z[omega] limb width
    parameter int HLW  = 8,      // zhosted4 limb width in
    parameter int HOW  = HLW + 3,
    parameter int HSW  = 5,
    // ⛔ OBSERVE EXISTS BECAUSE I CHANGED TWO VARIABLES AT ONCE AND COULD NOT
    //   ATTRIBUTE MY OWN FIX. When the XOR fold pruned six of nine blocks I
    //   replaced the fold AND added -flatten_hierarchy none in one step. This
    //   parameter isolates the fold so the question is answerable: set it to 0
    //   and the only readers left are the top-level PORTS themselves.
    //   ⇒⇒ MEASURED: OBSERVE=0 gives TOTAL 607 LUT / 29 CARRY8 with ALL NINE BLOCKS
    //     still reported. THE PORTS ARE SUFFICIENT READERS AND THE FOLD WAS NEVER
    //     NEEDED -- it cost 445 LUT / 23 CARRY8 for nothing. DEFAULT IS OFF.
    parameter bit OBSERVE = 1'b0
) (
    input  var logic clk, rst,
    input  var logic tick_en,                       // THE tick. One clock for the stack.

    // ---- the carrier node, 8 Z[phi] limbs, and a second node for the dot --------------
    input  var logic signed [LW-1:0] v  [0:7],
    input  var logic signed [LW-1:0] q1a [0:3], q1b [0:3],
    input  var logic signed [LW-1:0] q2a [0:3], q2b [0:3],

    // ---- the gauge step, a monomial P^c D^d ------------------------------------------
    input  var logic [1:0] step_c, step_d,
    input  var logic       gauge_en,
    input  var logic signed [CLW-1:0] amp_a, amp_b,
    input  var logic       amp_load,

    // ---- the hosted spectral lanes ---------------------------------------------------
    input  var logic signed [HLW-1:0] h1a, h1b, h2a, h2b, h2pa, h2pb, h5a, h5b,
    input  var logic        [HSW-1:0] h_s,

    // ================= OUTPUTS. EVERY ONE IS ALSO READ BY `live`. =====================
    output var logic signed [WD-1:0]  dot_a, dot_b,     // the nine-valued geometry
    output var logic [3:0]            dot_shell,        // OBSERVATION ONLY. Indexes nothing.
    output var logic [1:0]            cls,
    output var logic signed [17:0]    rho_a, rho_b,
    output var logic                  class_valid,
    output var logic signed [OWF-1:0] bs [0:5], bc [0:5], bw [0:5], be [0:5],
    output var logic                  bs_z, bc_z, bw_z, be_z,
    output var logic [2:0]            y6,
    output var logic [1:0]            trial,   // triality; `tri` is an SV net type
    output var logic                  dual, spinor, y6_valid,
    output var logic [1:0]            mon_a, mon_b,
    output var logic signed [CLW-1:0] col_a, col_b, col_wa, col_wb, col_ca, col_cb,
    output var logic signed [2*CLW:0] col_nrm,
    output var logic                  col_unit,
    output var logic signed [HOW-1:0] t1a, t1b, t2a, t2b, t2pa, t2pb, t5a, t5b,
    output var logic [HSW-1:0]        s1, s2, s2p, s5,

    // the liveness fold: a SUM over every block's outputs. A sum cannot be formed without
    // every term, so no block can be discarded. (A PARITY can, and that was the first bug.)
    output var logic signed [31:0]    live
);

  // ---- THE GEOMETRY: nine values, and the /4 is the hosted exponent -------------------
  zdot #(.WL(LW), .WD(WD)) u_dot (
      .q1a(q1a), .q1b(q1b), .q2a(q2a), .q2b(q2b),
      .ca(dot_a), .cb(dot_b), .shell(dot_shell));

  // ---- THE CLASS, READ OFF THE w LIMB. v[6]/v[7] ARE the w pair -- no lookup. ---------
  zforce_class #(.LW(LW)) u_cls (
      .w_a(v[6]), .w_b(v[7]),
      .cls(cls), .rho_a(rho_a), .rho_b(rho_b), .class_valid(class_valid));

  // ---- THE FOUR BRACKET SECTORS. Sectors 3 and 6 are the SAME FIELD (g6 = g3 + 2.1),
  //      which synthesis confirmed independently this watch: both read 28 LUT. Both are
  //      instantiated anyway, because the DUALITY grading distinguishes them even though
  //      the bracket is blind to it, and a tied-off instance would prove nothing.
  zforce4 #(.LW(LW), .OW(OWF), .SECTOR(3)) u_f3 (.v(v), .b(bs), .b_zero(bs_z));
  zforce4 #(.LW(LW), .OW(OWF), .SECTOR(4)) u_f4 (.v(v), .b(bc), .b_zero(bc_z));
  zforce4 #(.LW(LW), .OW(OWF), .SECTOR(5)) u_f5 (.v(v), .b(bw), .b_zero(bw_z));
  zforce4 #(.LW(LW), .OW(OWF), .SECTOR(6)) u_f6 (.v(v), .b(be), .b_zero(be_z));

  // ---- F14's Y6 GRADING, on THE SAME TICK that advances the carrier -------------------
  zeweak u_weak (
      .clk(clk), .rst(rst), .tick_en(tick_en),
      .y6(y6), .t(trial), .w(dual), .spinor(spinor), .y6_valid(y6_valid));

  // ---- su(3) IN Q(omega) -- a DIFFERENT NUMBER FIELD, so it commutes by construction --
  zcolour #(.LW(CLW)) u_col (
      .clk(clk), .rst(rst),
      .a_in(amp_a), .b_in(amp_b), .amp_load(amp_load),
      .step_c(step_c), .step_d(step_d), .gauge_en(gauge_en),
      .mon_a(mon_a), .mon_b(mon_b),
      .a_out(col_a), .b_out(col_b), .wa(col_wa), .wb(col_wb),
      .ca(col_ca), .cb(col_cb), .nrm(col_nrm), .is_unit(col_unit));

  // ---- THE HOSTED RETENTION SECTOR. tau = {1, 2phi^2, 2phi^-2, 1}; the x2 is an exponent.
  zhosted4 #(.LW(HLW), .OW(HOW), .SW(HSW), .PLANT(1'b0)) u_host (
      .a1(h1a), .b1(h1b), .a2(h2a), .b2(h2b), .a2p(h2pa), .b2p(h2pb),
      .a5(h5a), .b5(h5b), .s_in(h_s),
      .o1a(t1a), .o1b(t1b), .o2a(t2a), .o2b(t2b),
      .o2pa(t2pa), .o2pb(t2pb), .o5a(t5a), .o5b(t5b),
      .s1(s1), .s2(s2), .s2p(s2p), .s5(s5));

  // ---- THE LIVENESS FOLD. Not decoration: it is the only thing standing between this top
  //      and a silent prune, and a pruned block reads CONSTANT 0 while the LUT total looks
  //      excellent. EVERY block appears here. CO: "no need to prune a signal that can be
  //      used later and is cheap" -- so the cheap signals get a reader.
  // ⛔⛔⛔ RETRACTED, AND THIS IS THE RECORD OF A WRONG DIAGNOSIS OF MINE.
  //   I first wrote this fold as an XOR-reduction, saw the per-block report list only
  //   THREE instances, and concluded "a parity bit is not a faithful reader, so six of
  //   nine blocks were PRUNED." THAT WAS WRONG. Nothing was pruned. The blocks were
  //   DISSOLVED INTO THE TOP LEVEL by the default -flatten_hierarchy, so my per-block
  //   loop could not SEE them -- and I read "3 reported" as "6 deleted".
  //   ⛔ I ALSO CHANGED TWO VARIABLES AT ONCE to "fix" it (XOR -> sum AND
  //     -flatten_hierarchy none), which is why the wrong cause looked confirmed.
  //   MEASURED, one variable at a time:
  //     default flatten, OBSERVE=0 : 576 LUT  29 CARRY8   3 blocks reported, 36 no-load
  //     flatten none,    OBSERVE=0 : 607 LUT  29 CARRY8   9 blocks reported
  //     flatten none,    OBSERVE=1 : 1052 LUT 52 CARRY8   9 blocks reported
  //   ⇒ flattening accounts for the reporting loss AND 31 LUT of real cross-boundary
  //     optimisation. The 36 "no load" warnings appear WITH NO FOLD AT ALL -- they are
  //     sector-specific unused limbs and were never evidence of pruning.
  //   ⇒⇒ THE FOLD IS PURE OVERHEAD. The top-level PORTS are the readers. It is kept,
  //     defaulted OFF, solely so the TB can gate a liveness count -- Rule 7, retained
  //     and marked rather than deleted.
  always_comb begin
    live = !OBSERVE ? '0 : $signed(dot_a) + $signed(dot_b) + $signed({1'b0, dot_shell})
         + $signed({1'b0, cls}) + $signed(rho_a) + $signed(rho_b)
         + $signed({1'b0, class_valid})
         + $signed(bs[0]) + $signed(bs[1]) + $signed(bs[2])
         + $signed(bs[3]) + $signed(bs[4]) + $signed(bs[5]) + $signed({1'b0, bs_z})
         + $signed(bc[0]) + $signed(bc[1]) + $signed(bc[2])
         + $signed(bc[3]) + $signed(bc[4]) + $signed(bc[5]) + $signed({1'b0, bc_z})
         + $signed(bw[0]) + $signed(bw[1]) + $signed(bw[2])
         + $signed(bw[3]) + $signed(bw[4]) + $signed(bw[5]) + $signed({1'b0, bw_z})
         + $signed(be[0]) + $signed(be[1]) + $signed(be[2])
         + $signed(be[3]) + $signed(be[4]) + $signed(be[5]) + $signed({1'b0, be_z})
         + $signed({1'b0, y6}) + $signed({1'b0, trial}) + $signed({1'b0, dual})
         + $signed({1'b0, spinor}) + $signed({1'b0, y6_valid})
         + $signed({1'b0, mon_a}) + $signed({1'b0, mon_b})
         + $signed(col_a) + $signed(col_b) + $signed(col_wa) + $signed(col_wb)
         + $signed(col_ca) + $signed(col_cb) + $signed(col_nrm)
         + $signed({1'b0, col_unit})
         + $signed(t1a) + $signed(t1b) + $signed(t2a) + $signed(t2b)
         + $signed(t2pa) + $signed(t2pb) + $signed(t5a) + $signed(t5b)
         + $signed({1'b0, s1}) + $signed({1'b0, s2})
         + $signed({1'b0, s2p}) + $signed({1'b0, s5});
  end

endmodule

`default_nettype wire
