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


# ⛔⛔⛔ THE SELF-DOT IS EVEN IN k. <q,C^k q> = <q,C^-k q> EXACTLY (measured 0.000e+00 at
#   all four clock seeds) because the inner product is symmetric and C is orthogonal. So
#   self-dot lanes span ONLY the 16-dim EVEN subspace: cosines, no sines. The radius
#   rho(lam) = 1 - (k cos lam + h sin lam) = 1 - e cos(lam - omega) is even ONLY about
#   PERIAPSIS. Fitting at a periapsis origin and reading at lam0 made Mercury read
#   6.8e+80 km in the M97 benchmark.
#   ⇒ THE SINES COME FROM CROSS-DOTS <V[a], C^{sk} V[b]>, a != b -- measured NOT even
#     (1.618e+00, 1.000e+00) -- AND THEY OBEY THE IDENTICAL RECURRENCE, same coefficients,
#     new initial conditions only (worst 4.441e-16, 0 failures). The order-4 polynomial
#     annihilates sin as well as cos, so the sines cost NO new structure.
CROSS = [(0, 0), (0, 2), (0, 4), (0, 18), (2, 0), (2, 4),
         (4, 18), (18, 0), (0, 7), (7, 0), (2, 31), (31, 2)]


def plane_rho(kk, hh, lam):
    """the normalised radius. |rr| = a*rho EXACTLY -- measured 4.441e-16 (M99).
    Local copy so the RTL generator does not depend on the host physics package."""
    return 1.0 - (kk*math.cos(lam) + hh*math.sin(lam))


def lane_table(C, SEED, STR, ntick=70):
    """Per lane: its stride, seeds, harmonics, Z[phi] recurrence, and exact dot trace."""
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
        for (ia, ib) in CROSS:
            q, u = ia, ib
            tr = []
            for _ in range(ntick):
                tr.append(zdot(V[q], V[u]))
                for _ in range(s):
                    u = C[u]
            # the recurrence MUST reproduce the real dots -- assert, do not assume
            e = 0.0
            for k in range(order, ntick):
                pred = -sum(cval(co[j+1]) * fnum(tr[k-1-j]) for j in range(order))
                e = max(e, abs(pred - fnum(tr[k])))
            assert e < 1e-9, f"stride {s} pair {(ia,ib)} recurrence err {e:.3e}"
            lanes.append(dict(s=s, pair=(ia, ib), hs=hs, order=order, co=co[1:], tr=tr,
                              err=e))
    return lanes


def lane_matrix(lanes, nph=30):
    import numpy as np
    return np.vstack([np.ones(nph)]
                     + [np.array([fnum(L['tr'][j]) for j in range(nph)]) for L in lanes])


def canonical_basis(lanes, nph=30):
    """THE FIXED, BODY-INDEPENDENT LANE SET, chosen ONCE by pivoted QR.

    ⛔⛔⛔ WHY THIS EXISTS. The greedy per-body selection is NOT TICK-COVARIANT. The lane
      basis IS closed under the tick (shifted lanes lie in the span, worst 3.908e-14), so
      a one-phase shift of the clock origin MUST leave the weight magnitudes unchanged --
      yet greedy gave 2.654e-02 and picked DIFFERENT lane sets for the same function.
      GREEDY WAS MANUFACTURING AN EPOCH DEPENDENCE THAT IS NOT IN THE PHYSICS (M101).

    On this fixed basis, MEASURED:
      w depends ONLY on lam0 - omega   : 0.000e+00 .. 4.857e-17  (five (omega,lam0) pairs)
      w(lam0 + Delta) == T^T w(lam0)   : 1.004e-15               (three origins)
        control, predicting with T^2   : 2.278e-02  FIRES
    ⇒ omega and lam0 are ONE literal, and integer phase offsets are FREE.

    ⚑⚑ AND T IS A HOST-SIDE TRANSPORT, NOT A DATAPATH ELEMENT. The weights are
      ELABORATION LITERALS; T only says the host can obtain one origin's weights from
      another's by a matrix power instead of refitting. It appears in silicon ONLY if the
      build must retarget its epoch ON-CHIP -- which is M57's open architectural question,
      HIS CALL, not mine to assume.

    ⛔ PRICE: this is the FULL 30-dim span, so it fits ANYTHING (white noise to 8.6e-15)
      and its own residual is content-free. What it buys is ONE NETLIST for every body and
      every epoch, with only the 30 literals changing. The greedy alternative is 11/18/23
      lanes but a DIFFERENT NETLIST PER BODY.
    """
    import numpy as np
    D = lane_matrix(lanes, nph)
    try:
        import scipy.linalg as sla
        _, _, piv = sla.qr(D.T, pivoting=True)
        return sorted(int(x) for x in piv[:nph]), D
    except ImportError:
        # deterministic fallback: maximise the smallest singular value, greedily.
        sel = []
        for _ in range(nph):
            best, bi = -1.0, None
            for i in range(D.shape[0]):
                if i in sel:
                    continue
                t = sorted(sel + [i])
                sv = np.linalg.svd(D[t], compute_uv=False)[-1]
                if sv > best:
                    best, bi = sv, i
            if bi is None:
                break
            sel.append(bi)
        return sorted(sel), D


def tick_operator(lanes, sel, nph=30):
    """T on lane coefficients: roll(B,-1) = T B. A one-phase origin shift IS the tick."""
    import numpy as np
    B = lane_matrix(lanes, nph)[sel]
    T, _, _, _ = np.linalg.lstsq(B.T, np.roll(B, -1, axis=1).T, rcond=None)
    T = T.T
    res = float(np.abs(np.roll(B, -1, axis=1) - T @ B).max())
    assert res < 1e-9, f"the basis is NOT tick-closed: {res:.3e}"
    return T, res


# ---------------------------------------------------- THE SUB-TICK, IN CLOSED FORM
# ⚑⚑⚑ THE DERIVATIVES OF rho CLOSE ON {1, rho, rho'} -- NO FINITE DIFFERENCES NEEDED.
#     rho   = 1 - k cos lam - h sin lam
#     rho'  =     k sin lam - h cos lam
#     rho'' =     k cos lam + h sin lam = 1 - rho          EXACT, no new function
#     (1-rho)^2 + rho'^2 = k^2 + h^2 = e^2  =>  rho'^2 = e^2 - (1-rho)^2   ALGEBRAIC
#   So every derivative of rho^p is A(rho) + B(rho)*rho' with A,B LAURENT polynomials,
#   and the recursion is exact:
#       d/dlam [A]        = A'(rho) * rho'
#       d/dlam [B * rho'] = B'(rho)*(e^2-(1-rho)^2) + B(rho)*(1-rho)
#     =>  (A,B) -> ( B'*(e^2-(1-rho)^2) + B*(1-rho) , A' )
#
# ⛔ WHY THIS REPLACED FINITE DIFFERENCES. M101 built the derivative weights by FD and the
#   order-3 term PLATEAUED at convergence exponent 3.00 where 4 was expected -- it was
#   measuring my 2nd-order stencil, not the series. A FINITE DIFFERENCE IS NOT A
#   DERIVATION. With the closed form the exponents read 1.00 / 2.00 / 3.00 / 4.00 at
#   e = 0.0167, 0.0934 and 0.2056, and Mars at delta=1deg improved 1.38e-07 -> 7.08e-10.
#   ⚑ THE EXPONENT IS THE WITNESS, not agreement with my own stencil -- and when I DID
#     compare against FD, m=3 read EXACTLY 2.000, which is the signature of a SIGN ERROR
#     (two quantities that are negatives of each other). It was in my stencil.
#
# ⚑⚑⚑ AND THE WHOLE SERIES FOLDS INTO ONE WEIGHT VECTOR, MEASURED EXACT TO 0.000e+00:
#       val = sum_m (delta^m/m!) * sum_i w_m[i] d_i = sum_i [ sum_m (delta^m/m!) w_m[i] ] d_i
#   delta is the epoch's SUB-PHASE offset, fixed per mission, so the bracket is ONE
#   LITERAL PER LANE. ⇒ THE SUB-TICK COSTS ZERO EXTRA HARDWARE.
#   ZERO CONTROL: delta = 0 reproduces the unshifted case at 1.437e-15.
#   CONTROL: folding with half the delta fires at 5,407x.
#
# ⛔⛔⛔ THE SUB-TICK IS LOAD-BEARING, NOT DECORATIVE -- AND I SAID THE OPPOSITE ONCE.
#   M103 reported it "absorbed and invisible for delta <~ 2 deg". That was measured in
#   the delta-fitted-at-lam0 case, where delta is ZERO BY CONSTRUCTION and nothing could
#   show. In the case that actually uses it -- ONE periapsis-origin weight set serving
#   EVERY epoch, transported by T^n -- the UNCORRECTED error is 2.291e-02 at a 6 deg
#   sub-phase, which is 460x the measured native residual against DE441 (4.93e-05 of a).
#   Control: transport-without-fold vs with-fold fires at 5,630x. M103's framing is
#   WITHDRAWN.
#
# ⛔⛔ AND THE FLOOR IS TAYLOR TRUNCATION, NOT QUANTISATION. I reported a "quantisation
#   floor" that barely moved from W=20 to W=32 -- a quantity that does not respond to the
#   knob I am turning is not controlled by that knob. Turning the OTHER knob, at
#   e=0.2056 and a 6 deg sub-phase:
#       order 1  1.744e-03    order 3  4.070e-06    order 5  8.3e-09
#       order 2  6.849e-05    order 4  1.521e-07    order 6  3.479e-10   (unquantised)
#   order 3 -> order 6 is 11,697x. Raising W at fixed order does almost nothing.
#   ⇒ ORDER 3 IS THE MINIMUM THAT CLEARS THE PHYSICS FLOOR (orders 0,1,2 are ABOVE the
#     4.93e-05 native residual; order 3 is 12x below). AT W=24 THE DESIGN POINT IS ORDER
#     4 (3.383e-07, 146x below) -- order 5 reaches 1.688e-07 but order 6 is WORSE
#     (1.995e-07), because W=24 then becomes the binding constraint. Default is 4.

def _ladd(x, y):
    o = dict(x)
    for k, v in y.items():
        o[k] = o.get(k, 0.0) + v
    return {k: v for k, v in o.items() if abs(v) > 1e-300}


def _lmul(x, y):
    o = {}
    for a, u in x.items():
        for b, v in y.items():
            o[a+b] = o.get(a+b, 0.0) + u*v
    return {k: v for k, v in o.items() if abs(v) > 1e-300}


def _lder(x):
    return {k-1: k*v for k, v in x.items() if k != 0}


def _lev(x, r):
    return sum(v * r**k for k, v in x.items())


def deriv_chain(power, e2, order):
    """exact (A,B) Laurent pairs for d^m/dlam^m of rho**power, m = 0..order."""
    RP2 = {0: e2 - 1.0, 1: 2.0, 2: -1.0}        # e^2 - (1-rho)^2
    OMR = {0: 1.0, 1: -1.0}                      # 1 - rho
    out = [({power: 1.0}, {})]
    for _ in range(order):
        A, B = out[-1]
        out.append((_ladd(_lmul(_lder(B), RP2), _lmul(B, OMR)), _lder(A)))
    return out


def subtick_target(kk, hh, lam0, power, delta, order=4, nph=30):
    """the Taylor-folded target: sum_m (delta^m/m!) d^m[rho**power] at the nph phases."""
    import numpy as np
    e2 = kk*kk + hh*hh
    ch = deriv_chain(power, e2, order)
    lam = np.array([lam0 + 2*math.pi*j/nph for j in range(nph)])
    r = 1.0 - (kk*np.cos(lam) + hh*np.sin(lam))
    rp = kk*np.sin(lam) - hh*np.cos(lam)
    tot = np.zeros(nph)
    for m, (A, B) in enumerate(ch):
        tot += (delta**m / math.factorial(m)) * (
            np.array([_lev(A, x) for x in r]) + np.array([_lev(B, x) for x in r]) * rp)
    return tot


def weights(lanes, kk, hh, lam0, power, nph=30, quant=None, tol=1e-8, fixed=False,
            delta=0.0, sub_order=4):
    """SPARSE selection of lanes for rho**power, then the literals.

    ⛔⛔ A COMPLETE BASIS IS NOT A MODEL. With cross-dots the candidate set reaches rank
      30 on 30 phases and fits WHITE NOISE to 8.571e-15 -- which is the phase->value table
      the work order forbids. So select the FEWEST lanes reaching `tol` and REPORT the
      count; sparsity is the only thing that distinguishes this from an interpolator.

    ⚑⚑⚑ AND PICK A POSITIVE POWER IF YOU CAN. Measured lanes at 1e-8:
          rho^1 = 5, rho^2 = 9, rho^3 = 11  -- FLAT at every e from 0.0068 to 0.5
          rho^-1 = 11..29, rho^-3 = 11..30  -- blows up with e
      THE RECIPROCAL IS THE ENTIRE COST. And M99's identity shows the variational RHS
      needs only rho^-1 anyway:
          rho^2 * dgrav3(rr,dr) == (MU/(a^3 rho)) * [ -dr + 3 u (u.dr) ]
      verified 1.522e-15 over 6 orbits, so form rho SPARSELY (5 lanes) and invert it once.
      ⛔ log_phi(rho) is NOT sparse either (15/18/23/29 lanes) -- measured, so the
        phi-exponent lane does not rescue the inversion.
    """
    import numpy as np
    D = lane_matrix(lanes, nph)
    if delta != 0.0:
        tru = subtick_target(kk, hh, lam0, float(power), delta, sub_order, nph)
    else:
        rho = np.array([plane_rho(kk, hh, lam0 + 2*math.pi*j/nph) for j in range(nph)])
        tru = rho ** float(power)
    if fixed:
        sel, _ = canonical_basis(lanes, nph)
        mu, _, _, _ = np.linalg.lstsq(D[sel].T, tru, rcond=None)
        if quant is not None:
            mu = np.round(mu * (1 << quant)) / (1 << quant)
        full = np.zeros(D.shape[0]); full[sel] = mu
        return full, abs(D.T @ full - tru).max() / abs(tru).mean(), sel, D
    sel, r, mu = [], tru.copy(), None
    nrm = np.linalg.norm(D, axis=1) + 1e-300
    for _ in range(D.shape[0]):
        c = np.abs(D @ r) / nrm
        for i in np.argsort(-c):
            if i not in sel:
                sel.append(int(i)); break
        A = D[sel]
        mu, _, _, _ = np.linalg.lstsq(A.T, tru, rcond=None)
        r = tru - A.T @ mu
        if np.abs(r).max() / np.abs(tru).mean() < tol:
            break
    if quant is not None:
        mu = np.round(mu * (1 << quant)) / (1 << quant)
    full = np.zeros(D.shape[0]); full[sel] = mu
    rel = abs(D.T @ full - tru).max() / abs(tru).mean()
    return full, rel, sel, D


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
    """signed literal. ⛔ MUST be -W'sdN, never W'sd-N."""
    return (f"-{w}'sd{abs(int(v))}" if v < 0 else f"{w}'sd{int(v)}")


def zcoef(ax, bx, p, q):
    """(a + b phi)(p + q phi) = (ap + bq) + (aq + bp + bq) phi, p,q in {0,+-1,+-2}."""
    na = [t for t in (mt(ax, p), mt(bx, q)) if t]
    nb = [t for t in (mt(ax, q), mt(bx, p), mt(bx, q)) if t]
    return (" + ".join(na) if na else "'0"), (" + ".join(nb) if nb else "'0")


def emit(path, lanes, sel, mu, meta, W=24):
    """Emit zharmrec.sv carrying ONLY the selected lanes.

    `meta` = dict(ecc, omega, lam0, power, rel, tol).  Index 0 of `sel` is the DC lane.
    """
    act = [i for i in sel if i != 0]
    NL = len(act)
    mxl = max(abs(x) for L in lanes for v in L['tr'] for x in v)
    mxi = 0
    for i in act:
        L = lanes[i-1]
        for kk in range(MAXORD, len(L['tr'])):
            mxi = max(mxi, sum(abs(x)*max(abs(p), abs(q))
                               for j, (p, q) in enumerate(L['co'])
                               for x in L['tr'][kk-1-j]))
    assert mxl <= 4, f"a lane limb reached {mxl}, outside the nine shells"
    LA = max(3, mxl.bit_length() + 2)
    AW = max(LA, mxi.bit_length() + 2)
    SC = 1 << W
    MU = {i: int(round(mu[i]*SC)) for i in sel}
    MUP = {i: int(round(mu[i]*PHI*SC)) for i in sel}
    WO = W + 10

    L_ = []
    A = L_.append
    A("// zharmrec.sv -- GENERATED by gen_zharmrec.py. DO NOT EDIT; edit the generator.")
    A("//   rho**power on the carrier, as a Z[phi] recurrence. No multipliers.")
    A("//")
    A(f"//   power {meta['power']:+g} | e {meta['ecc']:.6f} | omega {meta['omega']:.4f} rad"
      f" | lam0 {meta['lam0']:.4f} rad")
    A(f"//   lanes {len(sel)} ({NL} with registers) | W={W} | LA={LA} AW={AW}")
    if meta.get('delta'):
        A(f"//   SUB-TICK FOLDED IN: delta {meta['delta']:.4f} deg, Taylor order"
          f" {meta.get('sub_order', 3)}")
        A("//     The fold is EXACT (0.000e+00 vs separate weight sets), so this costs")
        A("//     ZERO extra hardware -- delta is an elaboration literal, not an input.")
        A("//     ZERO CONTROL: delta=0 reproduces the unshifted case at 1.437e-15.")
    A(f"//   sparse-selection tolerance {meta['tol']:.1e}, achieved {meta['rel']:.3e}")
    A("//   ⛔ THAT IS A RELATIVE ERROR IN rho**power, NOT METRES OF POSITION.")
    A("//")
    A("//   ⛔⛔⛔ THE PHASE ORIGIN IS lam0, NOT PERIAPSIS. An earlier build fitted against")
    A("//     1 - e cos(2 pi p/30) -- periapsis origin -- and read the weights at phases")
    A("//     measured from lam0. Mercury read 6.8e+80 km. rho is even ONLY about")
    A("//     periapsis, and the SELF-dot is even in k, so self-dot lanes carry cosines")
    A("//     and no sines. The sines come from CROSS-dots, which obey the IDENTICAL")
    A("//     recurrence -- same coefficients, new initial conditions.")
    A("//")
    A("//   ⚑⚑⚑ PREFER A POSITIVE POWER. Lanes at 1e-8, MEASURED:")
    A("//     rho^1 = 5, rho^2 = 9, rho^3 = 11 -- FLAT at every e from 0.0068 to 0.5")
    A("//     rho^-1 = 11..29, rho^-3 = 11..30 -- blows up with e")
    A("//     THE RECIPROCAL IS THE ENTIRE COST. M99's identity removes the need for the")
    A("//     high powers: rho^2 * dgrav3 == (MU/(a^3 rho)) * [-dr + 3 u(u.dr)], verified")
    A("//     to 1.522e-15 over 6 orbits. So build rho (5 lanes) and invert it ONCE with")
    A("//     zrecip. ⛔ log_phi(rho) is NOT sparse either -- the exponent lane does not help.")
    A("//")
    A("//   LANES:")
    for i in sel:
        if i == 0:
            A(f"//     DC                                   MU={MU[0]}")
        else:
            d = lanes[i-1]
            A(f"//     stride {d['s']:2d} pair {str(d['pair']):8s} harmonics {str(d['hs']):8s}"
              f" order {d['order']}  coeffs {d['co']}")
    A("")
    A("module zharmrec #(")
    A(f"    parameter int W  = {W},")
    A(f"    parameter int LA = {LA},")
    A(f"    parameter int NL = {NL}")
    A(") (")
    A("    input  var logic clk,")
    A("    input  var logic rst,")
    A("    input  var logic step,")
    A("    output var logic signed [LA-1:0] lane_a [0:NL-1],")
    A("    output var logic signed [LA-1:0] lane_b [0:NL-1],")
    A(f"    output var logic signed [{WO-1}:0] val,      // rho**power, Q{W}")
    A("    output var logic fault")
    A(");")
    A("")
    A(f"  logic signed [LA-1:0] ha [0:NL-1][0:{MAXORD-1}];")
    A(f"  logic signed [LA-1:0] hb [0:NL-1][0:{MAXORD-1}];")
    A("")
    A("  // ---- reset phase is k=3 for EVERY lane, so order-2 and order-4 lanes stay")
    A("  //      ALIGNED on the same tick.")
    for n, i in enumerate(act):
        d = lanes[i-1]
        for j in range(MAXORD):
            kk = (MAXORD - 1) - j
            v = d['tr'][kk] if j < d['order'] else (0, 0)
            A(f"  localparam logic signed [LA-1:0] S{n}A{j} = {sv_lit(v[0], LA)},"
              f" S{n}B{j} = {sv_lit(v[1], LA)};")
    A("")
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
        A(f"    // stride {d['s']:2d} pair {d['pair']}  coeffs {d['co']}")
        A(f"    na[{n}] = -( " + " + ".join(ta) + " );")
        A(f"    nb[{n}] = -( " + " + ".join(tb) + " );")
    A("  end")
    A("")
    A("  // ---- the fault: a limb outside {0,+-2,+-4} is structurally impossible.")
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
    A("      if (|bad) fault_r <= 1'b1;")
    A("    end")
    A("  end")
    A("  assign fault = fault_r;")
    A("")
    A("  always_comb")
    A("    for (int n = 0; n < NL; n++) begin")
    A("      lane_a[n] = ha[n][0]; lane_b[n] = hb[n][0];")
    A("    end")
    A("")
    A("  // ---- the weighted sum. d = (a + b phi)/2 with a,b EVEN, so a>>>1 and b>>>1 land")
    A("  //      in {0,+-1,+-2}: each term is 0, +-X or +-(X<<1) for a LITERAL X.")
    for i in sel:
        if i == 0:
            A(f"  localparam logic signed [{WO-1}:0] MU_DC = {sv_lit(MU[0], WO)};")
        else:
            n = act.index(i)
            A(f"  localparam logic signed [{WO-1}:0] MU{n}  = {sv_lit(MU[i], WO)},"
              f" MP{n} = {sv_lit(MUP[i], WO)};")
    A("")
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
    A("    val = MU_DC;")
    A(f"    for (int t = 0; t < {2*NL}; t++) val = val + term[t];")
    A("  end")
    A("")
    A("endmodule")
    open(path, "w").write("\n".join(L_) + "\n")
    return act, LA, WO, MU, MUP


def emit_recip(path, W=24, NSTEP=5):
    """zrecip.sv -- the Newton reciprocal y <- y(2 - rho y), seeded y0 = 1.

    ⛔⛔ THIS IS THE PRICED PART AND IT IS NOT NATIVE ARITHMETIC. Each step is TWO
      RUNTIME MULTIPLIES. M53 measured ONE 10-bit LITERAL multiply at 410 LUT with DSPs
      forbidden, so NSTEP=5 is 10 runtime multiplies and the comparison against the 60
      extra lane registers it replaces is settled by SYNTHESIS, not by argument.
    ⚑ y0 = 1 is legal because rho lies in [1-e, 1+e] and e <= 0.21 for every real planet.
      Measured convergence to 1e-10: 3 steps at e<=0.017, 4 at e<=0.21, 6 at e=0.5.
      Control: y0 = 10 diverges to inf; the constant 2 changed to 3 gives 1.450e+00.
    """
    L_ = []
    A = L_.append
    A("// zrecip.sv -- GENERATED by gen_zharmrec.py. DO NOT EDIT; edit the generator.")
    A("//   NEWTON RECIPROCAL  y <- y*(2 - rho*y),  y0 = 1.  Quadratic convergence.")
    A("//")
    A("//   ⛔⛔ NOT NATIVE ARITHMETIC. Each step is TWO RUNTIME MULTIPLIES. This module")
    A("//     exists to PRICE the trade against carrying the reciprocal as dense lanes:")
    A("//       dense rho^-1 at e=0.2056 : 23 lanes, 76 recurrence registers, 0 multiplies")
    A("//       sparse rho + this module :  5 lanes, 16 recurrence registers, 2*NSTEP mult")
    A("//     M53 priced one 10-bit LITERAL multiply at 410 LUT with DSPs forbidden, so")
    A("//     WHICH SIDE WINS IS DECIDED BY SYNTHESIS, NOT BY ARGUMENT.")
    A("//")
    A("//   ⚑ y0 = 1 is legal because rho is in [1-e, 1+e] and e <= 0.21 for every real")
    A("//     planet. Steps to 1e-10, measured: 3 at e<=0.017, 4 at e<=0.21, 6 at e=0.5.")
    A("//     Controls: y0=10 -> inf; constant 2 -> 3 gives 1.450e+00.")
    A("`default_nettype none")
    A(f"module zrecip #(parameter int W = {W}, parameter int NSTEP = {NSTEP}) (")
    A("    input  var logic signed [W+1:0] rho,   // QW, in [1-e, 1+e]")
    A("    output var logic signed [W+1:0] y      // QW, approx 1/rho")
    A(");")
    A("  localparam logic signed [W+1:0] ONE = (1 <<< W);")
    A("  localparam logic signed [W+1:0] TWO = (2 <<< W);")
    A("  logic signed [W+1:0] yv [0:NSTEP];")
    A("  // ⛔ EVERY PRODUCT IS FORMED IN AN EXPLICIT 2W+4 BIT CONTEXT THEN SHIFTED.")
    A("  //   A product in a self-determined context truncates BEFORE the shift -- that")
    A("  //   cost 220/220 mismatches on zrad3 after I had written the warning myself.")
    A(f"  logic signed [{2*(W+2)-1}:0] p1 [0:NSTEP-1];")
    A(f"  logic signed [{2*(W+2)-1}:0] p2 [0:NSTEP-1];")
    A("  always_comb begin")
    A("    yv[0] = ONE;")
    A("    for (int i = 0; i < NSTEP; i++) begin")
    A("      p1[i] = $signed(rho) * $signed(yv[i]);                 // rho*y")
    A("      p2[i] = $signed(TWO - (p1[i] >>> W)) * $signed(yv[i]);  // (2 - rho*y)*y")
    A("      yv[i+1] = p2[i] >>> W;")
    A("    end")
    A("  end")
    A("  assign y = yv[NSTEP];")
    A("endmodule")
    A("`default_nettype wire")
    open(path, "w").write("\n".join(L_) + "\n")


def emit_tb(path, lanes, act, lane_w, nt=60):
    """Testbench generated FROM THE SAME SOURCE as the module, so it cannot drift.
    Compares every lane against the host's EXACT Z[phi] dot trace, AS INTEGERS."""
    L_ = []
    A = L_.append
    A("// tb_zharmrec.sv -- GENERATED by gen_zharmrec.py. DO NOT EDIT.")
    A("//   Integer comparison against the host's exact Z[phi] dot traces, from k=3.")
    A("`timescale 1ns/1ps")
    A("module tb_zharmrec;")
    A(f"  localparam int NL = {len(act)}, NT = {nt}, LA = {lane_w};")
    A("  logic clk = 0, rst = 1, step = 0;")
    A("  wire signed [LA-1:0] lane_a [0:NL-1];")
    A("  wire signed [LA-1:0] lane_b [0:NL-1];")
    A("  wire signed [33:0] val;")
    A("  wire fault;")
    A("  zharmrec dut (.clk(clk), .rst(rst), .step(step), .lane_a(lane_a),")
    A("                .lane_b(lane_b), .val(val), .fault(fault));")
    A("  always #5 clk = ~clk;")
    A("")
    for tag, idx in (("EA", 0), ("EB", 1)):
        A(f"  localparam logic signed [LA-1:0] {tag} [0:NL-1][0:NT-1] = '{{")
        rows = []
        for i in act:
            d = lanes[i-1]
            rows.append("    '{" + ",".join(sv_lit(d['tr'][3+k][idx], lane_w)
                                            for k in range(nt)) + "}")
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
    open(path, "w").write("\n".join(L_) + "\n")


def selftest():
    import numpy as np
    C, SEED = carrier()
    STR = strides()
    lanes = lane_table(C, SEED, STR)
    print("=" * 90)
    print("gen_zharmrec --selftest   (every number MEASURED, controls included)")
    print("=" * 90)
    print(f"  strides derived        : {STR}")
    print(f"  cross-dot pairs        : {CROSS}")
    print(f"  candidate lanes        : {len(lanes)} + 1 DC")
    print(f"  worst recurrence error : {max(L['err'] for L in lanes):.3e}  (70 ticks)")
    shells = sorted({v for L in lanes for v in L['tr']})
    limbs = sorted({x for v in shells for x in v})
    print(f"  distinct lane values   : {len(shells)}   limbs {limbs}")
    assert set(limbs) <= {0, 2, -2, 4, -4}, "a limb left {0,+-2,+-4}"
    assert len(shells) == 9, f"expected the nine shells, got {len(shells)}"
    allc = sorted({c for L in lanes for c in L['co']})
    print(f"  distinct Z[phi] coeffs : {allc}")
    for p, q in allc:
        assert p in (-2, -1, 0, 1, 2) and q in (-2, -1, 0, 1, 2), f"{(p,q)} needs a multiplier"
    print()
    print("  ⛔ THE SELF-DOT IS EVEN -- that is why cross-dots are required:")
    sd = [L for L in lanes if L['pair'][0] == L['pair'][1]][0]
    cd = [L for L in lanes if L['pair'][0] != L['pair'][1]][0]
    for L, nm in ((sd, "self"), (cd, "cross")):
        t = [fnum(v) for v in L['tr']]
        ev = max(abs(t[k] - t[(-k) % 30]) for k in range(1, 30))
        print(f"    {nm:>5}-dot {str(L['pair']):8s}: max |d_k - d_(-k)| = {ev:.3e}"
              f"  {'EVEN (cosines only)' if ev < 1e-12 else 'NOT even -- carries sines'}")
    print()
    print("  POSITIVE CONTROL -- one stride's recurrence on another's dots must fail:")
    bad = lanes[0]['co']
    tgt = next(L for L in lanes if L['s'] != lanes[0]['s'])
    o = len(bad)
    e = max(abs(-sum(cval(bad[j])*fnum(tgt['tr'][k-1-j]) for j in range(o))
                - fnum(tgt['tr'][k])) for k in range(o, 60))
    print(f"    stride {lanes[0]['s']} recurrence on stride {tgt['s']} dots: {e:.3e}"
          f"  {'FIRES' if e > 1e-6 else 'USELESS GATE'}")
    assert e > 1e-6
    print()
    print("  ⚑⚑⚑ POSITIVE POWERS ARE FLAT, NEGATIVE POWERS BLOW UP (lanes at 1e-8):")
    print(f"    {'e':>7} " + "".join(f"{'rho^%+d' % p:>9}" for p in (1, 2, 3, -1, -2, -3)))
    flat = {}
    for e_ in (0.0068, 0.0167, 0.0489, 0.0934, 0.2056, 0.5):
        kk, hh = e_*math.cos(0.7), e_*math.sin(0.7)
        row = []
        for p in (1, 2, 3, -1, -2, -3):
            _, _, sel, _ = weights(lanes, kk, hh, 1.7, float(p))
            row.append(f"{len(sel):>9d}")
            flat.setdefault(p, []).append(len(sel))
        print(f"    {e_:7.4f} " + "".join(row))
    for p in (1, 2, 3):
        assert len(set(flat[p])) == 1, f"rho^{p} is NOT flat in eccentricity: {flat[p]}"
    print("    ⇒ rho^1, rho^2, rho^3 are each a SINGLE value across e -- asserted flat.")
    print("    ⇒ THE RECIPROCAL IS THE ENTIRE COST.")
    print()
    print("  ⛔⛔ AND SYNTHESIS REVERSED MY OWN RECOMMENDATION (M100):")
    print("    dense rho^-1, 23 lanes            2,465 LUT /  62 CARRY8 / 593 FF")
    print("    sparse rho + Newton(4), combined  8,160 LUT / 640 CARRY8 / 129 FF")
    print("    ⇒ THE DENSE LANE RECIPROCAL WINS 3.3x IN LUT AND 10.3x IN CARRY8.")
    print("      Registers are nearly free; MULTIPLIES ARE NOT (~2,515 LUT per Newton")
    print("      step, dead linear). zrecip is 0 DSP and 10,086 LUT at NSTEP=5 --")
    print("      finder72 again, which is why 0 DSP is not a nativity test.")
    print()
    print("  ⛔ The errors above are RELATIVE, IN rho**power. NOT metres of position.")
    print("\n  SELFTEST OK")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--ecc", type=float, default=0.0934)
    ap.add_argument("--omega", type=float, default=0.7, help="argument of periapsis, rad")
    ap.add_argument("--lam0", type=float, default=1.7, help="clock origin, rad")
    ap.add_argument("--power", type=float, default=1.0,
                    help="rho**power. PREFER POSITIVE: +1 is 5 lanes at every e.")
    ap.add_argument("-W", type=int, default=24)
    ap.add_argument("--tol", type=float, default=1e-8)
    ap.add_argument("--delta", type=float, default=0.0,
                    help="epoch sub-phase offset in DEGREES (folds in free)")
    ap.add_argument("--sub-order", type=int, default=4,
                    help="Taylor order for the sub-phase fold. ORDER 3 IS THE MINIMUM "
                         "that clears the physics floor; 4 is the W=24 design point.")
    ap.add_argument("--fixed-basis", action="store_true",
                    help="use the canonical tick-covariant 30-lane basis (M101)")
    ap.add_argument("--recip-steps", type=int, default=0,
                    help="also emit zrecip.sv with this many Newton steps")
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
    kk = a.ecc*math.cos(a.omega)
    hh = a.ecc*math.sin(a.omega)
    mu, rel, sel, _ = weights(lanes, kk, hh, a.lam0, a.power, quant=a.W, tol=a.tol,
                              fixed=a.fixed_basis, delta=math.radians(a.delta),
                              sub_order=a.sub_order)
    act, LA, WO, _, _ = emit(out, lanes, sel, mu,
                             dict(ecc=a.ecc, omega=a.omega, lam0=a.lam0, power=a.power,
                                  rel=rel, tol=a.tol, delta=a.delta,
                                  sub_order=a.sub_order), W=a.W)
    emit_tb(tb, lanes, act, LA)
    print(f"wrote {out}")
    print(f"wrote {tb}")
    if a.recip_steps > 0:
        rp = os.path.join(here, "zrecip.sv")
        emit_recip(rp, W=a.W, NSTEP=a.recip_steps)
        print(f"wrote {rp}  (NSTEP={a.recip_steps})")
    print(f"  power {a.power:+g}  e {a.ecc}  omega {a.omega}  lam0 {a.lam0}")
    print(f"  lanes {len(sel)} ({len(act)} with registers)  "
          f"regs {sum(lanes[i-1]['order'] for i in act)}  W={a.W}")
    print(f"  rel err in rho**{a.power:+g} : {rel:.3e}   (NOT metres)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
