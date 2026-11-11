#!/usr/bin/env python3
# =====================================================================================
# su3_native.py -- THE COLOUR SECTOR'S LIE ALGEBRA, IN EXACT Z[omega]. NOTHING IMPORTED.
#
# WHY THIS FILE EXISTS: checked rather than recalled, M143 added zcolour.sv, its TB and
# two synth artifacts and NO HOST FILE. So the su(3) results -- the load-bearing claims
# under the whole colour sector -- live only in a commit message and in header comments.
# ⛔ THIS WATCH HAS TWICE CAUGHT PROSE-RECORDED NUMBERS BEING WRONG: the 1,057/1,086 pair
#   was ONE HARMONIC ON TWO CLOCKS (M146), and "C^30 = I" LEAKS AT 1% (M148). Prose is not
#   a gate.
#
# R18, verbatim: "The number field is Q(omega) subset Q(sqrt-3), native and
# contamination-free."  THE CARRIER IS Q(sqrt5). TWO DIFFERENT QUADRATIC FIELDS.
#     carrier : phi^2 = phi+1      x phi = (b, a+b)    sigma = (a+b,-b)   N = a^2+ab-b^2
#     colour  : omega^2 = -omega-1 x omega = (-b, a-b) sigma_3 = (a-b,-b) N = a^2-ab+b^2
#
# ⛔ CO, verbatim: "dont import shortcuts, if you want to test something, you go to the
#   native source and you do the test long form by finding the translation in our concept."
#   My first pass used numpy, complex and scipy.linalg.logm. THE TRANSLATION IS THE
#   MONOMIAL BASIS, and the CO had to say "you don't reckon we can scale up the monomials
#   in native form, do ya? lmao come on hailo". He was right. No imports here at all.
#
# Z[omega] element = integer pair (a,b) meaning a + b.omega.
# =====================================================================================
import sys

OUT, GATES = [], []


def ck(label, value, detail=""):
    GATES.append((label, bool(value)))
    OUT.append("  [%s] %-57s %s" % ("PASS" if value else "FAIL", label, detail))
    return bool(value)


# ---- Z[omega] arithmetic, omega^2 = -omega - 1 ---------------------------------
def wadd(u, v):
    return (u[0] + v[0], u[1] + v[1])


def wsub(u, v):
    return (u[0] - v[0], u[1] - v[1])


def wmul(u, v):
    a, b = u
    c, d = v
    # (a+b.w)(c+d.w) = ac + (ad+bc).w + bd.w^2,  w^2 = -w-1
    return (a * c - b * d, a * d + b * c - b * d)


def wnorm(u):
    a, b = u
    return a * a - a * b + b * b


def wsig3(u):
    a, b = u
    return (a - b, -b)


W0 = (0, 0)
W1 = (1, 0)
WW = (0, 1)                      # omega


def wpow(u, k):
    r = W1
    for _ in range(k % 3 if u == WW else k):
        r = wmul(r, u)
    return r


OM = [W1, WW, wmul(WW, WW)]      # omega^0, omega^1, omega^2

# ---- 3x3 matrices over Z[omega] ------------------------------------------------
def mz():
    return [[W0] * 3 for _ in range(3)]


def mid():
    M = mz()
    for i in range(3):
        M[i][i] = W1
    return M


def mmul(A, B):
    C = mz()
    for i in range(3):
        for j in range(3):
            s = W0
            for k in range(3):
                s = wadd(s, wmul(A[i][k], B[k][j]))
            C[i][j] = s
    return C


def msub(A, B):
    return [[wsub(A[i][j], B[i][j]) for j in range(3)] for i in range(3)]


def mscale(c, A):
    return [[wmul(c, A[i][j]) for j in range(3)] for i in range(3)]


def meq(A, B):
    return all(A[i][j] == B[i][j] for i in range(3) for j in range(3))


def mzero(A):
    return all(A[i][j] == W0 for i in range(3) for j in range(3))


def mtrace(A):
    s = W0
    for i in range(3):
        s = wadd(s, A[i][i])
    return s


# the Weyl-Heisenberg pair: P the cyclic SHIFT, D the omega-CLOCK
P = mz()
for i in range(3):
    P[(i + 1) % 3][i] = W1
D = mz()
for i in range(3):
    D[i][i] = OM[i]


def mpow(A, k):
    R = mid()
    for _ in range(k):
        R = mmul(R, A)
    return R


def mono(a, b):
    """P^a D^b."""
    return mmul(mpow(P, a % 3), mpow(D, b % 3))


def main():
    OUT.append("=== su(3) NATIVELY, IN EXACT Z[omega] -- NOTHING IMPORTED ==============")

    # ---- the field itself
    OUT.append("")
    OUT.append("--- THE FIELD: omega^2 = -omega-1, omega^3 = 1 ------------------------")
    OUT.append("   omega^2 = %s   omega^3 = %s" % (wmul(WW, WW), wmul(wmul(WW, WW), WW)))
    ck("omega^2 == (-1,-1) == -omega-1 exactly", wmul(WW, WW) == (-1, -1))
    ck("omega^3 == 1 exactly", wmul(wmul(WW, WW), WW) == W1)
    ck("N(omega) == 1, so omega is a UNIT", wnorm(WW) == 1)
    units = [(a, b) for a in range(-3, 4) for b in range(-3, 4) if wnorm((a, b)) == 1]
    OUT.append("   units of Z[omega] found : %s" % sorted(units))
    ck("the unit group has EXACTLY SIX elements {+-1,+-w,+-w^2}", len(units) == 6)
    # the norm must be multiplicative, exhaustively on a small box
    mult = sum(1 for a in range(-3, 4) for b in range(-3, 4)
               for c in range(-3, 4) for d in range(-3, 4)
               if wnorm(wmul((a, b), (c, d))) == wnorm((a, b)) * wnorm((c, d)))
    ck("the norm is MULTIPLICATIVE on all 2401 pairs", mult == 2401,
       "%d/2401" % mult)

    # ---- the Weyl-Heisenberg relation
    OUT.append("")
    OUT.append("--- D^b P^c = omega^{bc} P^c D^b  (the D-frame, R18) ------------------")
    hits = 0
    for b in range(3):
        for c in range(3):
            lhs = mmul(mpow(D, b), mpow(P, c))
            rhs = mscale(OM[(b * c) % 3], mmul(mpow(P, c), mpow(D, b)))
            if meq(lhs, rhs):
                hits += 1
    ck("D^b P^c == omega^{bc} P^c D^b on ALL 9 (b,c), exact matrices", hits == 9,
       "%d/9" % hits)

    # ---- THE BRACKET IDENTITY on all 81 monomial pairs
    OUT.append("")
    OUT.append("--- THE BRACKET: [P^aD^b, P^cD^d] = (w^{bc} - w^{ad}) P^{a+c}D^{b+d} --")
    ok81 = 0
    consts = []
    for a in range(3):
        for b in range(3):
            for c in range(3):
                for d in range(3):
                    X, Y = mono(a, b), mono(c, d)
                    lhs = msub(mmul(X, Y), mmul(Y, X))
                    kconst = wsub(OM[(b * c) % 3], OM[(a * d) % 3])
                    rhs = mscale(kconst, mono(a + c, b + d))
                    if meq(lhs, rhs):
                        ok81 += 1
                    consts.append(kconst)
    ck("the bracket identity holds on ALL 81 monomial pairs, exact", ok81 == 81,
       "%d/81" % ok81)

    # ---- THE IDENTITY IS UNREACHABLE BY ALGEBRA -- 9/9
    OUT.append("")
    OUT.append("--- THE IDENTITY IS UNREACHABLE BY ALGEBRA (not by a float rank) ------")
    OUT.append("   to land on P^0 D^0 you need c = -a and d = -b; then the constant is")
    OUT.append("   omega^{-ab} - omega^{-ab} = 0. Checked on all 9 candidates:")
    nine = 0
    for a in range(3):
        for b in range(3):
            c, d = (-a) % 3, (-b) % 3
            kconst = wsub(OM[(b * c) % 3], OM[(a * d) % 3])
            if kconst == W0:
                nine += 1
    ck("reaching the identity forces the constant to ZERO, all 9 candidates",
       nine == 9, "%d/9 -- THIS is why the closure is traceless 8" % nine)

    # ---- THE NORM CENSUS OF THE 81 STRUCTURE CONSTANTS
    OUT.append("")
    OUT.append("--- THE 81 STRUCTURE CONSTANTS: A NORM CENSUS FLOATS CANNOT SEE -------")
    cen = {}
    for kconst in consts:
        cen[wnorm(kconst)] = cen.get(wnorm(kconst), 0) + 1
    OUT.append("   norm census : %s" % dict(sorted(cen.items())))
    ck("the census is EXACTLY {0: 33, 3: 48} and nothing else",
       dict(sorted(cen.items())) == {0: 33, 3: 48})
    OUT.append("   N(1-omega) = %d   and 3 is the RAMIFIED PRIME of Q(omega)"
               % wnorm(wsub(W1, WW)))
    ck("3 == N(1-omega), measured not asserted", wnorm(wsub(W1, WW)) == 3)
    # every nonzero constant must be an ASSOCIATE of (1-omega): c/(1-omega) must be a unit
    assoc = 0
    nz = [c for c in consts if c != W0]
    for c in nz:
        # divide by (1-omega): multiply by its conjugate and divide by the norm 3
        num = wmul(c, wsig3(wsub(W1, WW)))
        if num[0] % 3 == 0 and num[1] % 3 == 0:
            q = (num[0] // 3, num[1] // 3)
            if wnorm(q) == 1:
                assoc += 1
    ck("EVERY nonzero structure constant is an ASSOCIATE of (1-omega)",
       assoc == len(nz), "%d/%d" % (assoc, len(nz)))
    OUT.append("  ⇒⇒ THE \"3\" OF su(3) IS THE RAMIFICATION OF Q(sqrt-3).")
    OUT.append("     Floats have no primes, so a matrix logarithm could only ever have")
    OUT.append("     given the dimension.")

    # ---- THE CLOSURE WALK: 2 -> 3 -> 5 -> 8, and (0,0) NEVER enters
    OUT.append("")
    OUT.append("--- THE CLOSURE WALK FROM {P, D} -------------------------------------")
    S = {(1, 0), (0, 1)}
    sizes = [len(S)]
    for _ in range(8):
        new = set(S)
        for (a, b) in S:
            for (c, d) in S:
                kconst = wsub(OM[(b * c) % 3], OM[(a * d) % 3])
                if kconst != W0:
                    new.add(((a + c) % 3, (b + d) % 3))
        if new == S:
            break
        S = new
        sizes.append(len(S))
    OUT.append("   walk sizes : %s" % " -> ".join(str(s) for s in sizes))
    OUT.append("   reached    : %s" % sorted(S))
    ck("the walk reaches EXACTLY 8 monomials (an exact count, not >= 8)",
       len(S) == 8, "dim su(3) = 8")
    ck("the IDENTITY (0,0) NEVER enters the closure", (0, 0) not in S)
    ck("the walk is 2 -> 3 -> 5 -> 8", sizes == [2, 3, 5, 8], "%s" % sizes)

    # ---- MUB: every overlap numerator is a UNIT
    OUT.append("")
    OUT.append("--- MUB, NATIVELY: 'every overlap numerator is a UNIT of Z[omega]' ----")
    V = [[OM[(j * k) % 3] for k in range(3)] for j in range(3)]   # v_j = (1, w^j, w^2j)
    eig = 0
    for j in range(3):
        Pv = [W0] * 3
        for i in range(3):
            s = W0
            for k in range(3):
                s = wadd(s, wmul(P[i][k], V[j][k]))
            Pv[i] = s
        want = [wmul(OM[(-j) % 3], V[j][k]) for k in range(3)]
        if Pv == want:
            eig += 1
    ck("P v_j == omega^{-j} v_j in exact integers, all 3", eig == 3, "%d/3" % eig)
    nrm = [sum(wnorm(V[j][k]) for k in range(3)) for j in range(3)]
    OUT.append("   |v_j|^2 (sum of norms) : %s" % nrm)
    ck("|v_j|^2 == 3 for every j, so 1/3 is 'unit over the register size'",
       all(x == 3 for x in nrm))
    # ⛔ MY FIRST VERSION COMPUTED THE WRONG NINE AND ITS OWN GATE CAUGHT IT, reading
    #   norm 0. The v_j are P's EIGENVECTORS, and eigenvectors of a unitary with distinct
    #   eigenvalues are ORTHOGONAL -- so overlaps WITHIN that basis are correctly zero.
    #   MUB is about the CROSS-overlaps between the P-eigenbasis and the D-eigenbasis.
    #   D is DIAGONAL, so its eigenvectors are the standard basis e_k, and
    #       <v_j, e_k> = omega^{jk}
    #   -- NINE of them, each a UNIT. ⚑ THE PROSE SAID ONLY "all nine overlap numerators
    #   have norm 1", WHICH GAVE ME NO WAY TO KNOW WHICH NINE. That is exactly the cost of
    #   a claim recorded in prose instead of in a gate.
    # the P-eigenbasis is orthogonal -- a separate true fact, kept
    within = []
    for j in range(3):
        for l in range(3):
            if j == l:
                continue
            s = W0
            for k in range(3):
                s = wadd(s, wmul(wsig3(V[j][k]), V[l][k]))
            within.append(s)
    ck("the P-eigenbasis is ORTHOGONAL: within-basis overlaps are EXACTLY 0",
       all(o == W0 for o in within), "6/6 -- distinct eigenvalues of a unitary")
    # THE MUB STATEMENT: cross-overlaps with D's eigenbasis (the standard basis)
    cross = [V[j][k] for j in range(3) for k in range(3)]     # <v_j, e_k> = omega^{jk}
    OUT.append("   cross-overlap numerators <v_j, e_k> : %s" % cross)
    OUT.append("   their norms                         : %s" % [wnorm(c) for c in cross])
    ck("all NINE cross-basis overlap numerators are UNITS (norm exactly 1)",
       all(wnorm(c) == 1 for c in cross),
       "9/9 -- stronger than nine floats reading 0.3333")
    ck("and each equals omega^{jk} exactly",
       all(V[j][k] == OM[(j * k) % 3] for j in range(3) for k in range(3)))
    OUT.append("  ⇒ with |v_j|^2 = 3, the normalised overlap is 1/sqrt(3) and |.|^2 = 1/3:")
    OUT.append("    1/3 IS 'A UNIT OVER THE REGISTER SIZE', which is the native statement.")

    # ---- sigma_3 CARRIES THE D-FRAME TO THE P-FRAME
    OUT.append("")
    OUT.append("--- THE FRAME 'INCONSISTENCY' IS sigma_3 (R18 vs R19) -----------------")
    Dinv = mpow(D, 2)
    Pinv = mpow(P, 2)
    cD = mmul(mmul(D, P), mmul(Dinv, Pinv))      # D P D^-1 P^-1
    cP = mmul(mmul(P, D), mmul(Pinv, Dinv))      # P D P^-1 D^-1
    OUT.append("   D P D^-1 P^-1 = %s . I" % (cD[0][0],))
    OUT.append("   P D P^-1 D^-1 = %s . I" % (cP[0][0],))
    ck("the two frames give omega.I and omega^2.I -- Galois conjugates",
       cD[0][0] == OM[1] and cP[0][0] == OM[2])
    ck("sigma_3 maps one commutator to the other, entrywise",
       [[wsig3(cD[i][j]) for j in range(3)] for i in range(3)] == cP)
    s3D = [[wsig3(D[i][j]) for j in range(3)] for i in range(3)]
    s3P = [[wsig3(P[i][j]) for j in range(3)] for i in range(3)]
    ck("sigma_3(D) == D^-1 and sigma_3(P) == P", meq(s3D, Dinv) and meq(s3P, P))
    OUT.append("  ⇒ sigma_3 INVERTS the clock and FIXES the shift: COLOUR and FLAVOUR are")
    OUT.append("    GALOIS CONJUGATE GRADINGS. The CO called this before I measured it:")
    OUT.append("    \"two sides to the same coin just not well kept in the corpus.\"")
    # ⛔ and the retraction, gated so it cannot be re-asserted
    F = mz()
    for i in range(3):
        for j in range(3):
            F[i][j] = OM[(i * j) % 3]
    ordF = None
    R = mid()
    for k in range(1, 9):
        R = mmul(R, F)
        if all(meq(R, mscale(u, mid())) for u in [R[0][0]]) and \
           meq(R, mscale(R[0][0], mid())):
            ordF = k
            break
    ck("⛔ RETRACTED AND GATED: the Fourier F is NOT sigma_3 (F has order 4, sigma_3 is 2)",
       ordF != 2, "F reaches a scalar at k=%s; sigma_3 is an order-2 involution" % ordF)

    # ---- ⛔ PLANTED FAULTS: THE CARRIER'S RULES IN THE COLOUR FIELD
    OUT.append("")
    OUT.append("--- ⛔ PLANTED FAULTS: the CARRIER'S rules in the COLOUR field --------")
    OUT.append("   (the precise mistake the CO stopped: \"go to the corpus first\")")

    def wmul_phi(u, v):
        """THE CARRIER'S rule phi^2 = phi+1, wrongly used in Z[omega]."""
        a, b = u
        c, d = v
        return (a * c + b * d, a * d + b * c + b * d)

    def wnorm_phi(u):
        a, b = u
        return a * a + a * b - b * b

    om_phi = [(1, 0), (0, 1), wmul_phi((0, 1), (0, 1))]
    bad_cen = {}
    for a in range(3):
        for b in range(3):
            for c in range(3):
                for d in range(3):
                    kconst = wsub(om_phi[(b * c) % 3], om_phi[(a * d) % 3])
                    bad_cen[wnorm(kconst)] = bad_cen.get(wnorm(kconst), 0) + 1
    OUT.append("   (a) carrier MULTIPLICATION rule -> census %s"
               % dict(sorted(bad_cen.items())))
    ck("fault (a) the CARRIER's phi^2=phi+1 in Z[omega] FIRES",
       dict(sorted(bad_cen.items())) != {0: 33, 3: 48})
    bad2 = {}
    for kconst in consts:
        bad2[wnorm_phi(kconst)] = bad2.get(wnorm_phi(kconst), 0) + 1
    OUT.append("   (b) carrier NORM a^2+ab-b^2  -> census %s" % dict(sorted(bad2.items())))
    ck("fault (b) the CARRIER's norm in Z[omega] FIRES",
       dict(sorted(bad2.items())) != {0: 33, 3: 48})
    OUT.append("  ⇒ if the census survived either substitution it would not be measuring")
    OUT.append("    Q(omega) at all. Both fire, so it is.")

    bad = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad), len(GATES)))
    for l in bad:
        OUT.append("  FAILED: %s" % l)
    OUT.append("SU3_NATIVE_%s" % ("VERIFIED" if not bad else "FAIL"))
    print("\n".join(OUT))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
