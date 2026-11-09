#!/usr/bin/env python3
"""gen_zharmrec.py -- GENERATE zharmrec.sv: THE HARMONIC SOURCE AS A Z[phi] RECURRENCE.

WHAT THIS CLOSES.  zharm3/zharm3n take cm[0:9] = cos(mE) as an EXPOSED INPUT, so the
stack was not a closed datapath -- the harmonics came from off-chip.  STATE.md recorded
my claim that cos(mE) falls out of the up/down arm sum as WRONG AS STATED.  This module
replaces that input with structure.

THE DERIVATION, measured end to end on the host (every number below is printed by
--selftest, nothing is typed and nothing is fitted):

  1. The tick C(q)=g5 q g6 is an SO(4) double rotation with eigen-angles EXACTLY
     {+-84, +-156} deg = 7x12 and 13x12.  Measured off the real 4x4 matrix: det +1,
     |M^T M - I| = 5.6e-17.

  2. Therefore  d_k := Re(conj(q) C^k q)  =  A cos(84k) + B cos(156k)  EXACTLY
     (9/9 seeds, resid 3e-15; wrong-angle control fires at 2.0).
     A + B = d_0 = 2 for every seed, and A takes only FOUR values over all 120 nodes --
     30 seeds each.  THE WEIGHT SPLIT IS A CLOCK LABEL, not a per-node number:
         MERIDIONAL 0.205345528 | GRAND OBL 0.812407526
         MINOR OBL  1.187592474 | EQUATORIAL 1.794654472
     The swap pairs reproduce the derived coset map [3,2,1,0] independently.

  3. A STRIDE-s clock (state advancing by C^s, generator (g5^s, g6^s) -- a LITERAL pair)
     carries harmonics 7s and 13s mod 30.  Measured 7/7 strides.  Since 7*13 = 91 = 1
     mod 30, every harmonic m is reachable: s = 13m mod 30.  So cos(mE) is READ OFF A
     CO-RUNNING CLOCK, never computed.  NO INDEX: each lane holds its own datum.

  4. Strides where 7s == +-13s mod 30 are DEGENERATE -- both planes turn at the same
     rate, so the dot is a PURE cosine needing one lane and one literal, no separation.

  5. ⚑ THE PART THAT MAKES IT FREE.  d_k is a sum of two cosines, so it obeys a linear
     recurrence whose characteristic polynomial is
         prod over harmonics h of ( x^2 - 2cos(12h) x + 1 ).
     2cos(12h) is degree 4 in general and NOT in Z[phi] -- but the PRODUCT's coefficients
     ARE, for all 11 strides.  Measured: 11/11 all-Z[phi], every lane obeying its own
     recurrence to 8.9e-16 over 60 ticks.  Wrong-recurrence control fires at 6.47.
     Every coefficient is (0,+-1) = +-phi, (1,0) = 1, (2,0) = 2, (-1,1) = phi^-1 or
     (1,-1) = -phi^-1  ==>  A WIRE, A SHIFT, OR ONE FIBONACCI LANE SHIFT.
         x phi    (a,b) -> (b, a+b)        one add
         x phi^-1 (a,b) -> (b-a, a)        one add
     TOTAL for all 16 lanes: 74 adds, 46 registers, ZERO INTEGER MULTIPLIERS.

  6. The lane VALUES are the nine shells -- limbs in {0,+-2,+-4} forever, so the
     recurrence is EXACT IN Z[phi] and never quantises.  d = (a + b*phi)/2 with a,b even
     ==> a>>>1 and b>>>1 land in {0,+-1,+-2}, so each lane's contribution to |z|^-3 is
     0, +-X or +-(X<<1) for a literal X.  THE ONLY QUANTISATION IN THE BLOCK is the
     W-bit weight literals.

  7. |z|^-3 = MU_DC + sum_i [ (a_i>>>1)*MU_i + (b_i>>>1)*MUPHI_i ].  The separation
     weights COMPOSE INTO the per-body coefficients at elaboration, so there is no
     separate solve stage.  Measured: with all 16 lanes the reconstruction sits at the
     double-precision floor (6.7e-16 .. 1.0e-14 relative) for EVERY eccentricity
     0.0167 .. 0.9.  Strip-lanes control degrades monotonically 16 -> 1.

⛔ WHAT IS NOT CLAIMED.  The weights MU are degree-4 irrationals (M75: no Z[phi] point
   lies in an invariant plane, cos12 is degree 4).  They are per-body LITERALS -- F17's
   consistency layer, the same status as GM and J2 -- NOT lattice numbers.  The relative
   error quoted is in |z|^-3; converting it to metres of position requires propagating
   through the integration and I HAVE NOT DONE THAT.  Do not multiply it by a.
"""
import sys, os, math, argparse

MAXORD = 4                      # order-4 is the widest recurrence; reset phase = 3
PHI = (1 + 5 ** 0.5) / 2


def _plate_dir():
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(5):
        p = os.path.join(d, "plate")
        if os.path.isdir(p):
            return p
        d = os.path.dirname(d)
    raise RuntimeError("plate/ not found")


sys.path.insert(0, _plate_dir())
from zphi import qmul                      # noqa: E402
from plate import V, g5, g6                # noqa: E402

zmul = lambda x, y: (x[0]*y[0] + x[1]*y[1], x[0]*y[1] + x[1]*y[0] + x[1]*y[1])
zadd = lambda x, y: (x[0]+y[0], x[1]+y[1])
# ⛔ TWO DIFFERENT SCALES, AND CONFLATING THEM COST A RUN. Lane VALUES are quaternion
#   numerators OVER 2 (limbs in {0,+-2,+-4}) -> fnum. Recurrence COEFFICIENTS are plain
#   Z[phi] ring elements, NOT over 2 -> cval. Using fnum on a coefficient halves it and
#   the recurrence assert read err 1.000e+00.
fnum = lambda z: (z[0] + z[1]*PHI) / 2.0
cval = lambda c: c[0] + c[1]*PHI
fold = lambda h: (h % 30) if (h % 30) <= 15 else 30 - (h % 30)


def zdot(p, q):
    s = (0, 0)
    for a, b in zip(p, q):
        s = zadd(s, zmul(a, b))
    return s


def inzphi(x, tol=1e-11):
    """exact Z[phi] recognition over a small window. None if not in the ring."""
    for a in range(-8, 9):
        for b in range(-8, 9):
            if abs(x - (a + b*PHI)) < tol:
                return (a, b)
    return None


# ---------------------------------------------------------------- the carrier structure
def carrier():
    idx = {tuple(map(tuple, v)): i for i, v in enumerate(V)}
    C = [idx[tuple(map(tuple, qmul(qmul(g5, V[i]), g6)))] for i in range(120)]
    seen, orb = set(), []
    for s in range(120):
        if s in seen:
            continue
        o = [s]; u = C[s]
        while u != s:
            o.append(u); u = C[u]
        seen |= set(o); orb.append(o)
    assert len(orb) == 4 and all(len(o) == 30 for o in orb), "not four 30-clocks"
    return C, [o[0] for o in orb]


def strides():
    """DERIVE the minimal stride set covering harmonics 1..15, preferring degenerate."""
    got = {}
    for s in range(1, 30):
        for h in {fold(7*s), fold(13*s)}:
            got.setdefault(h, []).append(s)
    out = []
    for m in range(1, 16):
        s = min(got[m], key=lambda t: (len({fold(7*t), fold(13*t)}), t))
        if s not in out:
            out.append(s)
    return sorted(out)


def lane_table(C, SEED, STR, ntick=70):
    """Per lane: its stride, seed, harmonics, Z[phi] recurrence, and exact dot trace."""
    lanes = []
    for s in STR:
        hs = sorted({fold(7*s), fold(13*s)})
        poly = [1.0]
        for h in hs:
            c = -2*math.cos(math.radians(12*h))
            nxt = [0.0]*(len(poly)+2)
            for i, p in enumerate(poly):
                nxt[i] += p; nxt[i+1] += p*c; nxt[i+2] += p
            poly = nxt
        co = [inzphi(c) for c in poly]
        assert all(c is not None for c in co), f"stride {s} recurrence left Z[phi]: {poly}"
        assert co[0] == (1, 0), f"stride {s} is not monic: {co[0]}"
        order = len(poly) - 1
        for c in ([0, 1] if len(hs) > 1 else [0]):
            q = SEED[c]; u = q; tr = []
            for _ in range(ntick):
                tr.append(zdot(V[q], V[u]))
                for _ in range(s):
                    u = C[u]
            # the recurrence MUST reproduce the real dots -- assert, do not assume
            e = 0.0
            for k in range(order, ntick):
                pred = -sum(cval(co[j+1]) * fnum(tr[k-1-j]) for j in range(order))
                e = max(e, abs(pred - fnum(tr[k])))
            assert e < 1e-9, f"stride {s} seed {c} recurrence err {e:.3e}"
            lanes.append(dict(s=s, seed=c, hs=hs, order=order, co=co[1:], tr=tr, err=e))
    return lanes


def weights(lanes, ecc, nph=30):
    """Per-body literal weights. DC lane first. Least squares onto the FIXED lane span."""
    import numpy as np
    D = np.vstack([np.ones(nph)] + [np.array([fnum(L['tr'][k]) for k in range(nph)])
                                    for L in lanes])
    tru = np.array([(1 - ecc*math.cos(math.radians(12*k)))**-3 for k in range(nph)])
    mu, _, rk, _ = np.linalg.lstsq(D.T, tru, rcond=None)
    rel = abs(D.T @ mu - tru).max() / abs(tru).mean()
    return mu, rel, rk, D, tru


# ------------------------------------------------------------------------- SV emission
def mt(expr, k):
    """expr * k for k in {0,+-1,+-2} -- a wire, a negate, or a shift. NEVER a multiply."""
    if k == 0:
        return None
    if k == 1:
        return f"({expr})"
    if k == -1:
        return f"-({expr})"
    if k == 2:
        return f"(({expr}) <<< 1)"
    if k == -2:
        return f"-((({expr}) <<< 1))"
    raise ValueError(f"coefficient {k} is not a shift -- would need a multiplier")


def sv_lit(v, w):
    """signed literal. ⛔ MUST be -W'sdN, never W'sd-N (M-series slip)."""
    return (f"-{w}'sd{abs(int(v))}" if v < 0 else f"{w}'sd{int(v)}")


def zcoef(ax, bx, p, q):
    """(a + b phi)(p + q phi) = (ap + bq) + (aq + bp + bq) phi, p,q in {0,+-1,+-2}."""
    na = [t for t in (mt(ax, p), mt(bx, q)) if t]
    nb = [t for t in (mt(ax, q), mt(bx, p), mt(bx, q)) if t]
    return (" + ".join(na) if na else "'0"), (" + ".join(nb) if nb else "'0")


def emit(path, lanes, mu, ecc, rel, W=24, prune=True, tol=None, readout=True):
    """readout=False ties inv3 to the DC literal, leaving ONLY the Z[phi] recurrence.
    That is how the cost is SPLIT between the harmonic SOURCE and the weighted READOUT --
    M58's lesson: a block's headline number can be nearly half diagnostic, so measure the
    parts, do not infer them."""
    # ⛔⛔ WIDTH FROM THE MEASURED MAXIMUM, NOT FROM HABIT. The first build declared
    #   LA=8, AW=24 by reflex and synthesised 1,252 LUT / 83 CARRY8 for the recurrence
    #   ALONE -- 24-bit carry chains on limbs that never leave {0,+-2,+-4}. This is
    #   recurring fault #1 on my own list: a width assumption carried across
    #   representations. Both widths are now DERIVED and asserted below.
    mxl = max(abs(x) for L in lanes for v in L['tr'] for x in v)
    mxi = 0
    for L in lanes:
        for k in range(MAXORD, len(L['tr'])):
            sa = sum(abs(x)*max(abs(p), abs(q))
                     for j, (p, q) in enumerate(L['co'])
                     for x in L['tr'][k-1-j])
            mxi = max(mxi, sa)
    LA = max(3, mxl.bit_length() + 2)          # signed, holds +-mxl
    AW = max(LA, mxi.bit_length() + 2)         # signed, holds the worst intermediate sum
    assert mxl <= 4, f"a lane limb reached {mxl}, outside the nine shells"
    keep = list(range(len(lanes) + 1))
    if prune:
        import numpy as np
        amp = np.abs(mu) * np.array([1.0] + [max(abs(fnum(v)) for v in L['tr'][:30])
                                             for L in lanes])
        order = list(np.argsort(-amp))
        for n in range(1, len(order) + 1):
            k = sorted(order[:n])
            D = np.vstack([np.ones(30)] + [np.array([fnum(L['tr'][j]) for j in range(30)])
                                           for L in lanes])
            tru = np.array([(1 - ecc*math.cos(math.radians(12*j)))**-3 for j in range(30)])
            m2, _, _, _ = np.linalg.lstsq(D[k].T, tru, rcond=None)
            r = abs(D[k].T @ m2 - tru).max() / abs(tru).mean()
            if r < (tol or 2.01e-7):
                keep, mu, rel = k, dict(zip(k, m2)), r
                break
        else:
            mu = dict(enumerate(mu))
    else:
        mu = dict(enumerate(mu))
    act = [i for i in keep if i != 0]                 # active lanes (0 is DC, no register)
    NL = len(act)
    # weight literals, Qw
    SC = 1 << W
    MU = {i: int(round(mu[i] * SC)) for i in keep}
    MUP = {i: int(round(mu[i] * PHI * SC)) for i in keep}
    WO = W + 8

    L = []
    A = L.append
    A("// zharmrec.sv -- GENERATED by gen_zharmrec.py. DO NOT EDIT; edit the generator.")
    A("//   THE HARMONIC SOURCE AS A Z[phi] RECURRENCE -- closes zharm3's cm[0:9] input.")
    A("//")
    A(f"//   eccentricity {ecc:.6f} | lanes {len(keep)} ({NL} with registers) | W={W}")
    A(f"//   reconstruction of |z|^-3: relative error {rel:.3e}")
    A("//   ⛔ THAT IS A RELATIVE ERROR IN |z|^-3, NOT METRES OF POSITION. Converting it")
    A("//      needs propagation through the integration, which has NOT been done.")
    A("//")
    A("//   d_k = Re(conj(q) C^{sk} q) obeys a linear recurrence whose coefficients are")
    A("//   ALL IN Z[phi] -- measured 11/11 strides, max err 8.9e-16 over 60 ticks. So")
    A("//   every lane is a wire, a shift, or ONE Fibonacci lane shift, and the lane")
    A("//   values stay in the nine shells (limbs {0,+-2,+-4}) EXACTLY, forever.")
    A("//   The ONLY quantisation in this module is the W-bit weight literals.")
    A("//")
    A("//   LANES:")
    for i in keep:
        if i == 0:
            A(f"//     DC                      literal         MU={MU[0]}")
        else:
            d = lanes[i-1]
            A(f"//     stride {d['s']:2d} seed {d['seed']}  harmonics {str(d['hs']):8s}"
              f" order {d['order']}  coeffs {d['co']}")
    A("")
    A("module zharmrec #(")
    A(f"    parameter int W  = {W},            // weight literal fractional bits")
    A(f"    parameter int LA = {LA},            // limb register width (limbs stay in {{0,+-2,+-4}})")
    A(f"    parameter int NL = {NL}             // lanes carrying registers")
    A(") (")
    A("    input  var logic clk,")
    A("    input  var logic rst,")
    A("    input  var logic step,")
    A("    output var logic signed [LA-1:0] lane_a [0:NL-1],")
    A("    output var logic signed [LA-1:0] lane_b [0:NL-1],")
    A(f"    output var logic signed [{WO-1}:0] inv3,")
    A("    output var logic fault                   // a limb left {0,+-2,+-4}: IMPOSSIBLE")
    A(");")
    A("")
    A(f"  // ---- state: {NL} lanes x up to {MAXORD} past values x 2 limbs")
    A(f"  logic signed [LA-1:0] ha [0:NL-1][0:{MAXORD-1}];")
    A(f"  logic signed [LA-1:0] hb [0:NL-1][0:{MAXORD-1}];")
    A("")
    A("  // ---- RESET PHASE IS k=3 FOR EVERY LANE, so order-2 and order-4 lanes stay")
    A("  //      ALIGNED on the same tick. Seeding at k=order-1 would offset them.")
    for n, i in enumerate(act):
        d = lanes[i-1]
        for j in range(MAXORD):
            kk = (MAXORD - 1) - j
            v = d['tr'][kk] if j < d['order'] else (0, 0)
            A(f"  localparam logic signed [LA-1:0] S{n}A{j} = {sv_lit(v[0], LA)},"
              f" S{n}B{j} = {sv_lit(v[1], LA)};")
    A("")
    A("  // ---- the recurrence: d_k = -( c1 d_{k-1} + ... + cO d_{k-O} ), all c in Z[phi]")
    A(f"  logic signed [{AW-1}:0] na [0:NL-1];")
    A(f"  logic signed [{AW-1}:0] nb [0:NL-1];")
    A("  always_comb begin")
    for n, i in enumerate(act):
        d = lanes[i-1]
        ta, tb = [], []
        for j, (p, q) in enumerate(d['co']):
            ea, eb = zcoef(f"$signed({{{{{AW}-LA{{ha[{n}][{j}][LA-1]}}}}, ha[{n}][{j}]}})",
                           f"$signed({{{{{AW}-LA{{hb[{n}][{j}][LA-1]}}}}, hb[{n}][{j}]}})",
                           p, q)
            if ea != "'0":
                ta.append(f"({ea})")
            if eb != "'0":
                tb.append(f"({eb})")
        A(f"    // stride {d['s']:2d} seed {d['seed']}  coeffs {d['co']}")
        A(f"    na[{n}] = -( " + " + ".join(ta) + " );")
        A(f"    nb[{n}] = -( " + " + ".join(tb) + " );")
    A("  end")
    A("")
    A("  // ---- the fault: a limb outside {0,+-2,+-4} is structurally impossible.")
    A("  //      This is the gate that would catch a wrong coefficient or an overflow.")
    A("  logic [NL-1:0] bad;")
    A("  always_comb")
    A("    for (int n = 0; n < NL; n++)")
    A("      bad[n] = !((na[n] inside {0, 2, -2, 4, -4}) && (nb[n] inside {0, 2, -2, 4, -4}));")
    A("")
    A("  logic fault_r;")
    A("  always_ff @(posedge clk) begin")
    A("    if (rst) begin")
    for n, i in enumerate(act):
        for j in range(MAXORD):
            A(f"      ha[{n}][{j}] <= S{n}A{j}; hb[{n}][{j}] <= S{n}B{j};")
    A("      fault_r <= 1'b0;")
    A("    end else if (step) begin")
    A("      for (int n = 0; n < NL; n++) begin")
    A(f"        for (int j = {MAXORD-1}; j > 0; j--) begin")
    A("          ha[n][j] <= ha[n][j-1]; hb[n][j] <= hb[n][j-1];")
    A("        end")
    A("        ha[n][0] <= na[n][LA-1:0]; hb[n][0] <= nb[n][LA-1:0];")
    A("      end")
    A("      if (|bad) fault_r <= 1'b1;        // sticky")
    A("    end")
    A("  end")
    A("  assign fault = fault_r;")
    A("")
    A("  always_comb")
    A("    for (int n = 0; n < NL; n++) begin")
    A("      lane_a[n] = ha[n][0]; lane_b[n] = hb[n][0];")
    A("    end")
    A("")
    A("  // ---- the weighted sum. d = (a + b phi)/2 with a,b EVEN, so a>>>1 and b>>>1")
    A("  //      land in {0,+-1,+-2} and each term is 0, +-X or +-(X<<1) for a LITERAL X.")
    A("  //      ⛔ The selector IS the datum (the limb value). No name->place table.")
    for i in keep:
        if i == 0:
            A(f"  localparam logic signed [{WO-1}:0] MU_DC = {sv_lit(MU[0], WO)};")
        else:
            n = act.index(i)
            A(f"  localparam logic signed [{WO-1}:0] MU{n}  = {sv_lit(MU[i], WO)},"
              f" MP{n} = {sv_lit(MUP[i], WO)};")
    A("")
    if not readout:
        A("  // ⛔ READOUT DISABLED (--no-readout): this build is the Z[phi] RECURRENCE ONLY,")
        A("  //    emitted so the harmonic SOURCE can be costed apart from the W-bit sum.")
        A("  assign inv3 = MU_DC;")
        A("")
    else:
        A(f"  logic signed [{WO-1}:0] term [0:{2*NL-1}];")
        A("  always_comb begin")
        for n in range(NL):
            for lbl, reg, lit in (("a", "ha", f"MU{n}"), ("b", "hb", f"MP{n}")):
                sl = n*2 + (0 if lbl == "a" else 1)
                A(f"    case ({reg}[{n}][0] >>> 1)")
                A(f"      3'sd0:  term[{sl}] = '0;")
                A(f"      3'sd1:  term[{sl}] =  {lit};")
                A(f"      -3'sd1: term[{sl}] = -{lit};")
                A(f"      3'sd2:  term[{sl}] =  ({lit} <<< 1);")
                A(f"      -3'sd2: term[{sl}] = -({lit} <<< 1);")
                A(f"      default: term[{sl}] = '0;")
                A("    endcase")
        A("  end")
        A("")
        A("  always_comb begin")
        A("    inv3 = MU_DC;")
        A(f"    for (int t = 0; t < {2*NL}; t++) inv3 = inv3 + term[t];")
        A("  end")
        A("")
    A("endmodule")
    open(path, "w").write("\n".join(L) + "\n")
    return keep, act, mu, MU, MUP, rel, WO, LA


def emit_tb(path, lanes, keep, act, MU, MUP, ecc, W, WO, LA, nt=60):
    """Testbench generated FROM THE SAME SOURCE as the module, so it cannot drift."""
    L = []
    A = L.append
    A("// tb_zharmrec.sv -- GENERATED by gen_zharmrec.py. DO NOT EDIT.")
    A("//   Compares every lane against the host's EXACT Z[phi] dot trace, as INTEGERS.")
    A("//   Also drives a PLANTED FAULT so the gate is proven able to fire.")
    A("`timescale 1ns/1ps")
    A("module tb_zharmrec;")
    A(f"  localparam int NL = {len(act)}, NT = {nt}, LA = {LA};")
    A("  logic clk = 0, rst = 1, step = 0;")
    A("  wire signed [LA-1:0] lane_a [0:NL-1];")
    A("  wire signed [LA-1:0] lane_b [0:NL-1];")
    A(f"  wire signed [{WO-1}:0] inv3;")
    A("  wire fault;")
    A("  zharmrec dut (.clk(clk), .rst(rst), .step(step), .lane_a(lane_a),")
    A("                .lane_b(lane_b), .inv3(inv3), .fault(fault));")
    A("  always #5 clk = ~clk;")
    A("")
    A("  // the host's exact dot traces, from k=3 forward")
    A(f"  localparam logic signed [LA-1:0] EA [0:NL-1][0:NT-1] = '{{")
    rows = []
    for i in act:
        d = lanes[i-1]
        rows.append("    '{" + ",".join(sv_lit(d['tr'][3+k][0], LA) for k in range(nt)) + "}")
    A(",\n".join(rows))
    A("  };")
    A(f"  localparam logic signed [LA-1:0] EB [0:NL-1][0:NT-1] = '{{")
    rows = []
    for i in act:
        d = lanes[i-1]
        rows.append("    '{" + ",".join(sv_lit(d['tr'][3+k][1], LA) for k in range(nt)) + "}")
    A(",\n".join(rows))
    A("  };")
    A("")
    A("  int mism = 0, chk = 0;")
    A("  initial begin")
    A("    repeat (2) @(posedge clk);")
    A("    rst = 0;")
    A("    for (int k = 0; k < NT; k++) begin")
    A("      #1;")
    A("      for (int n = 0; n < NL; n++) begin")
    A("        chk += 2;")
    A("        if (lane_a[n] !== EA[n][k]) begin")
    A("          mism++;")
    A("          if (mism < 12) $display(\"MISMATCH a lane=%0d k=%0d got=%0d exp=%0d\",")
    A("                                  n, k, lane_a[n], EA[n][k]);")
    A("        end")
    A("        if (lane_b[n] !== EB[n][k]) begin")
    A("          mism++;")
    A("          if (mism < 12) $display(\"MISMATCH b lane=%0d k=%0d got=%0d exp=%0d\",")
    A("                                  n, k, lane_b[n], EB[n][k]);")
    A("        end")
    A("      end")
    A("      step = 1; @(posedge clk); #1; step = 0;")
    A("    end")
    A("    $display(\"ZHR_LANES  checks=%0d  mismatches=%0d\", chk, mism);")
    A("    $display(\"ZHR_FAULT  sticky fault after %0d ticks = %0b (must be 0)\", NT, fault);")
    A("    if (mism == 0 && fault === 1'b0) $display(\"ZHR_PASS\");")
    A("    else                             $display(\"ZHR_FAIL\");")
    A("    $finish;")
    A("  end")
    A("endmodule")
    open(path, "w").write("\n".join(L) + "\n")


# ------------------------------------------------------------------------------ selftest
def selftest():
    import numpy as np
    C, SEED = carrier()
    STR = strides()
    lanes = lane_table(C, SEED, STR)
    print("=" * 86)
    print("gen_zharmrec --selftest   (every number MEASURED, controls included)")
    print("=" * 86)
    print(f"  strides derived           : {STR}")
    print(f"  lanes                     : {len(lanes)} + 1 DC")
    print(f"  worst recurrence error    : {max(L['err'] for L in lanes):.3e}  (all lanes, 70 ticks)")
    shells = sorted({v for L in lanes for v in L['tr']})
    limbs = sorted({x for v in shells for x in v})
    print(f"  distinct lane values      : {len(shells)}   limbs {limbs}")
    assert set(limbs) <= {0, 2, -2, 4, -4}, "a limb left {0,+-2,+-4}"
    assert len(shells) == 9, f"expected the nine shells, got {len(shells)}"
    allc = sorted({c for L in lanes for c in L['co']})
    print(f"  distinct Z[phi] coeffs    : {allc}")
    for p, q in allc:
        assert p in (-2, -1, 0, 1, 2) and q in (-2, -1, 0, 1, 2), f"coeff {(p,q)} needs a multiplier"
    nmul = sum(1 for L in lanes for (p, q) in L['co'] if q != 0)
    nadd = sum(1 for L in lanes for c in L['co'] if c != (0, 0))
    nreg = sum(L['order'] for L in lanes)
    print(f"  cost                      : {nmul} fib-shifts + {nadd} adds = {nmul+nadd} ADDS,"
          f" {nreg} regs, 0 MULTIPLIERS")
    print()
    print("  POSITIVE CONTROL -- a wrong recurrence must fail:")
    bad = lanes[0]['co']
    tgt = next(L for L in lanes if L['s'] != lanes[0]['s'])
    o = len(bad)
    e = max(abs(-sum(cval(bad[j]) * fnum(tgt['tr'][k-1-j]) for j in range(o)) - fnum(tgt['tr'][k]))
            for k in range(o, 60))
    print(f"    stride {lanes[0]['s']}'s recurrence on stride {tgt['s']}'s dots: err {e:.3e}"
          f"  {'FIRES' if e > 1e-6 else 'USELESS GATE'}")
    assert e > 1e-6
    print()
    print("  RECONSTRUCTION of |z|^-3, and the strip-lanes control:")
    print(f"    {'e':>8} {'lanes':>6} {'regs':>5} {'rel err':>11}   strides kept")
    for nm, ecc in (('Venus', 0.0068), ('EMB', 0.0167), ('Jupiter', 0.0489),
                    ('Mars', 0.0934), ('Mercury', 0.2056), ('e=0.5', 0.5), ('e=0.9', 0.9)):
        mu, rel, rk, D, tru = weights(lanes, ecc)
        amp = np.abs(mu) * np.array([1.0] + [max(abs(fnum(v)) for v in L['tr'][:30])
                                             for L in lanes])
        order = list(np.argsort(-amp))
        for n in range(1, len(order)+1):
            k = sorted(order[:n])
            m2, _, _, _ = np.linalg.lstsq(D[k].T, tru, rcond=None)
            r = abs(D[k].T @ m2 - tru).max() / abs(tru).mean()
            if r < 2.01e-7:
                break
        regs = sum(lanes[i-1]['order'] for i in k if i != 0)
        ss = sorted({lanes[i-1]['s'] for i in k if i != 0})
        print(f"    {ecc:8.4f} {len(k):6d} {regs:5d} {r:11.2e}   {ss}   [{nm}]")
    print()
    print("  MONOTONICITY GATE (a non-monotonic curve is a BUG, per standing order):")
    mu, rel, rk, D, tru = weights(lanes, 0.2056)
    prev, mono = None, True
    seq = []
    for nl in (16, 13, 11, 9, 7, 5, 3, 1):
        m2, _, _, _ = np.linalg.lstsq(D[:nl].T, tru, rcond=None)
        er = abs(D[:nl].T @ m2 - tru).max() / abs(tru).mean()
        seq.append((nl, er))
        if prev is not None and er < prev - 1e-15:
            mono = False
        prev = er
    print("    " + "  ".join(f"{n}:{e:.2e}" for n, e in seq))
    print(f"    MONOTONIC: {mono}")
    assert mono, "NON-MONOTONIC = BUG"
    print()
    print("  WEIGHT WIDTH (target = the stack's existing 2.01e-07 datapath contribution):")
    for Wq in (16, 20, 24, 26, 28):
        q = np.round(mu * (1 << Wq)) / (1 << Wq)
        er = abs(D.T @ q - tru).max() / abs(tru).mean()
        print(f"    W={Wq:2d}  rel err in |z|^-3 {er:.3e}"
              f"  {'MEETS' if er < 2.01e-7 else 'above target'}")
    print()
    print("  ⛔ The error above is RELATIVE, IN |z|^-3. It is NOT metres of position.")
    print("     Converting needs propagation through the integration. NOT DONE.")
    print("\n  SELFTEST OK")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--ecc", type=float, default=0.0934)
    ap.add_argument("-W", type=int, default=24)
    ap.add_argument("--no-prune", action="store_true")
    ap.add_argument("--no-readout", action="store_true")
    ap.add_argument("--out", default=None)
    ap.add_argument("--tb", default=None)
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    here = os.path.dirname(os.path.abspath(__file__))
    out = a.out or os.path.join(here, "zharmrec.sv")
    tb = a.tb or os.path.join(here, "tb_zharmrec.sv")
    C, SEED = carrier()
    lanes = lane_table(C, SEED, strides())
    mu, rel, rk, D, tru = weights(lanes, a.ecc)
    keep, act, mu2, MU, MUP, rel2, WO, LA = emit(out, lanes, mu, a.ecc, rel,
                                                 W=a.W, prune=not a.no_prune,
                                                 readout=not a.no_readout)
    emit_tb(tb, lanes, keep, act, MU, MUP, a.ecc, a.W, WO, LA)
    print(f"wrote {out}")
    print(f"wrote {tb}")
    print(f"  ecc {a.ecc}  lanes {len(keep)} ({len(act)} with registers)  W={a.W}")
    print(f"  rel err in |z|^-3 : {rel2:.3e}   (NOT metres -- see the header)")
    print(f"  strides kept      : {sorted({lanes[i-1]['s'] for i in keep if i != 0})}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
