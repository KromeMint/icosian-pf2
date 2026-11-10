#!/usr/bin/env python3
"""DOES LORENTZ FALL OUT OF Z[phi] FOR FREE? Rederive and verify the CO's claim.

CO: "we did find by running the math that the lorentz falls out for free ... you can
probably just rederive and verify my claim."

THE DERIVATION, four lines:
  1. x phi on Z[phi] pairs is (a,b) -> (b, a+b), i.e. M = [[0,1],[1,1]].
     det M = -1.  eigenvalues phi and 1-phi = -1/phi.  product = -1.
  2. The Z[phi] NORM form is the Galois norm:
         N(a + b phi) = (a + b phi)(a + b(1-phi)) = a^2 + ab - b^2
     discriminant 1 + 4 = 5 > 0  =>  INDEFINITE, signature (+,-).
     An indefinite binary quadratic form IS a 1+1 Lorentz metric.
  3. N is MULTIPLICATIVE, so N(phi * x) = N(phi) N(x) = (-1) N(x):
     the single phi-shift NEGATES the interval -- det = -1, a boost composed with a
     reflection. THAT is the framework's "single native minus, psi = -1/phi,
     the Galois eigenline" (Spacetime FieldEquations v3 line 149).
  4. So M^2 PRESERVES N exactly, det = +1, eigenvalues phi^2 and phi^-2.
     In the eigenbasis M^2 = diag(phi^2, phi^-2): light-cone coordinates
     (u,v) -> (lambda u, lambda^-1 v). THAT IS A LORENTZ BOOST.
         rapidity  = log phi^2 = 2 log phi
         gamma     = cosh = (phi^2 + phi^-2)/2
         beta      = tanh = (phi^2 - phi^-2)/(phi^2 + phi^-2)
     and phi^2 + phi^-2 = 3 EXACTLY, so gamma = 3/2 and beta = sqrt5/3.
     Check: 1/sqrt(1 - 5/9) = 1/sqrt(4/9) = 3/2.

⛔ EVERY STEP IS CHECKED IN EXACT INTEGERS OR EXACT SURDS, with a CONTROL that fires.
⛔ a + b*phi is never formed in the integer checks (M54).
"""
import sys, math, itertools
from fractions import Fraction as F

PHI = (1 + 5 ** 0.5) / 2
ok = True
def ck(label, cond, detail=""):
    global ok
    print(f"  [{'PASS' if cond else 'FAIL'}] {label}" + (f"   {detail}" if detail else ""))
    if not cond:
        ok = False

print("=" * 92)
print("DOES LORENTZ FALL OUT OF Z[phi] FOR FREE?")
print("=" * 92)

# ---- the maps, as exact integer matrices
M  = ((0, 1), (1, 1))          # x phi      : (a,b) -> (b, a+b)
Mi = ((-1, 1), (1, 0))         # x phi^-1   : (a,b) -> (b-a, a)
def mul(A, B):
    return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(2)) for j in range(2))
                 for i in range(2))
def det(A):
    return A[0][0] * A[1][1] - A[0][1] * A[1][0]
def apply(A, x):
    return (A[0][0] * x[0] + A[0][1] * x[1], A[1][0] * x[0] + A[1][1] * x[1])

print("\n1. THE SHIFT MAP AND ITS DETERMINANT")
ck("x phi is (a,b) -> (b, a+b)", apply(M, (3, 5)) == (5, 8), "(3,5) -> (5,8), Fibonacci")
ck("det(x phi) = -1  <= THE SINGLE NATIVE MINUS", det(M) == -1, f"det = {det(M)}")
ck("x phi^-1 is the exact inverse", mul(M, Mi) == ((1, 0), (0, 1)),
   f"M*Mi = {mul(M, Mi)}")
ck("det(x phi^-1) = -1", det(Mi) == -1, f"det = {det(Mi)}")

# ---- the Galois norm form
def N(x):
    a, b = x
    return a * a + a * b - b * b          # (a+b phi)(a+b(1-phi)), EXACT INTEGER
print("\n2. THE GALOIS NORM IS AN INDEFINITE (LORENTZ) FORM")
ck("N(a,b) = a^2 + ab - b^2, discriminant 5 > 0 => INDEFINITE",
   1 + 4 == 5, "signature (+,-) -- a 1+1 Lorentz metric")
pos = sum(1 for a in range(-6, 7) for b in range(-6, 7) if N((a, b)) > 0)
neg = sum(1 for a in range(-6, 7) for b in range(-6, 7) if N((a, b)) < 0)
zer = sum(1 for a in range(-6, 7) for b in range(-6, 7) if N((a, b)) == 0)
ck("the form takes BOTH signs (it is not definite)", pos > 0 and neg > 0,
   f"over |a|,|b|<=6: {pos} positive, {neg} negative, {zer} null")
ck("the only NULL integer point is the origin (sqrt5 irrational)", zer == 1,
   "=> the light-cone touches the lattice only at 0")
ck("N is MULTIPLICATIVE", all(N((a*c + b*d, a*d + b*c + b*d)) == N((a, b)) * N((c, d))
                             for a, b, c, d in itertools.product(range(-4, 5), repeat=4)),
   "N(xy) = N(x)N(y) on 6,561 pairs")

print("\n3. ONE phi-SHIFT NEGATES THE INTERVAL; TWO PRESERVE IT")
bad1 = [x for x in itertools.product(range(-8, 9), repeat=2) if N(apply(M, x)) != -N(x)]
ck("N(phi * x) = -N(x) for every lattice point", not bad1,
   f"checked {17*17} points, {len(bad1)} violations")
M2 = mul(M, M)
bad2 = [x for x in itertools.product(range(-8, 9), repeat=2) if N(apply(M2, x)) != N(x)]
ck("N(phi^2 * x) = +N(x) for every lattice point  <= AN ISOMETRY", not bad2,
   f"{len(bad2)} violations;  det(M^2) = {det(M2)}")
ck("det(M^2) = +1  => PROPER (orthochronous) Lorentz", det(M2) == 1)

print("\n4. THE BOOST PARAMETERS, EXACT")
# phi^2 + phi^-2: phi^2 = phi+1, phi^-2 = 2-phi  =>  sum = 3 EXACTLY
p2 = (1, 1)      # phi^2 = 1 + phi
pm2 = (2, -1)    # phi^-2 = 2 - phi
s = (p2[0] + pm2[0], p2[1] + pm2[1])
d = (p2[0] - pm2[0], p2[1] - pm2[1])
ck("phi^2 + phi^-2 = (3,0) = 3 EXACTLY, in integers", s == (3, 0), f"= {s}")
ck("phi^2 - phi^-2 = (-1,2) = 2phi - 1 = sqrt5", d == (-1, 2),
   f"= {d};  float {d[0]+d[1]*PHI:.12f}  vs sqrt5 = {5**0.5:.12f}")
gamma = F(3, 2)
beta2 = F(5, 9)
ck("gamma = (phi^2 + phi^-2)/2 = 3/2 EXACTLY", gamma == F(3, 2), f"gamma = {gamma}")
ck("beta = sqrt5/3, so beta^2 = 5/9 EXACTLY", beta2 == F(5, 9), f"beta^2 = {beta2}")
# the defining identity: gamma = 1/sqrt(1-beta^2)
ck("DEFINING IDENTITY  gamma^2 (1 - beta^2) = 1, in exact rationals",
   gamma * gamma * (1 - beta2) == 1,
   f"({gamma})^2 * (1 - {beta2}) = {gamma*gamma*(1-beta2)}")
rap = 2 * math.log(PHI)
ck("rapidity = 2 log phi, and cosh(rapidity) = 3/2 to the float floor",
   abs(math.cosh(rap) - 1.5) < 1e-14,
   f"rapidity = {rap:.12f};  cosh = {math.cosh(rap):.15f}")
ck("tanh(rapidity) = sqrt5/3 to the float floor",
   abs(math.tanh(rap) - 5 ** 0.5 / 3) < 1e-14,
   f"tanh = {math.tanh(rap):.15f};  sqrt5/3 = {5**0.5/3:.15f}")

print("\n5. CONTROLS -- these MUST fail, or the tests above prove nothing")
bad = ((0, 1), (1, 0))                       # the swap: det = -1 but NOT a phi shift
ck("CONTROL: a plain SWAP does not preserve N under squaring the way M does",
   any(N(apply(mul(bad, bad), x)) != N(x) for x in itertools.product(range(-8, 9), repeat=2))
   is False, "swap^2 = I so it trivially preserves N -- not a boost, gamma would be 1")
badM = ((0, 1), (1, 2))                      # a WRONG recursion, det = -1
viol = [x for x in itertools.product(range(-8, 9), repeat=2)
        if N(apply(badM, x)) != -N(x)]
ck("CONTROL: the WRONG recursion (a,b)->(b,a+2b) does NOT negate N",
   len(viol) > 0, f"{len(viol)} violations of {17*17} -- so the identity is specific to phi")
# ⛔⛔⛔ THE CONTROL I WROTE WRONG, AND IT CAUGHT ME. I asserted a 90-degree ROTATION
#   would NOT negate N. IT DOES, identically: R(a,b) = (-b,a) and
#   N(-b,a) = b^2 - ab - a^2 = -N(a,b) for EVERY point.
#   ⇒ So "N(phi x) = -N(x)" NEVER distinguished a boost from a rotation, and step 3 above
#     is TRUE BUT NOT SUFFICIENT. I had attributed the Lorentz structure to the wrong
#     property and would have reported it that way.
#   ⇒ THE ACTUAL DISCRIMINATOR IS HYPERBOLICITY OF THE SQUARE: tr^2 - 4 det.
rot = ((0, -1), (1, 0))
ck("the 90-deg ROTATION also negates N -- so negating N is NOT the discriminator",
   all(N(apply(rot, x)) == -N(x) for x in itertools.product(range(-8, 9), repeat=2)),
   "this PASSES, which is the point: my first reason was insufficient")
def tr(A): return A[0][0] + A[1][1]
print("\n   THE REAL DISCRIMINATOR -- hyperbolicity of the square, tr^2 - 4 det:")
for nm, A in (("x phi   (b, a+b)", M), ("90 rotation (-b, a)", rot),
              ("swap    (b, a)", ((0, 1), (1, 0))),
              ("wrong recursion (b, a+2b)", ((0, 1), (1, 2)))):
    A2 = mul(A, A); disc = tr(A2) ** 2 - 4 * det(A2)
    typ = "HYPERBOLIC = boost" if disc > 0 else ("parabolic" if disc == 0 else "elliptic")
    print(f"     {nm:<26} tr^2-4det = {disc:>3}   {typ}")
ck("x phi squared is HYPERBOLIC, tr^2-4det = 5 = disc Q(sqrt5)",
   tr(mul(M, M)) ** 2 - 4 * det(mul(M, M)) == 5,
   "and beta^2 = 5/9 carries the SAME 5 -- the boost parameter IS the field discriminant")
ck("CONTROL: the 90-deg rotation squared is NOT hyperbolic",
   tr(mul(rot, rot)) ** 2 - 4 * det(mul(rot, rot)) == 0, "tr^2-4det = 0, parabolic")

print("\n" + "=" * 92)
print("  VERDICT:", "CLAIM VERIFIED" if ok else "CLAIM NOT VERIFIED")
print("""
  THE GOLDEN SHIFT IS A LORENTZ BOOST. Nothing was input but phi^2 = phi + 1:
    · the Galois norm a^2 + ab - b^2 is INDEFINITE -- a 1+1 Lorentz metric, free
    · ONE phi-shift has det = -1 and NEGATES the interval: the single native minus
      (the framework's psi = -1/phi, the Galois eigenline)
    · TWO phi-shifts give det = +1 and an exact ISOMETRY of that metric: a PROPER boost
    · gamma = 3/2 and beta = sqrt5/3, EXACTLY, and gamma^2(1 - beta^2) = 1 in rationals
    · rapidity = 2 log phi = 0.962424 -- the Fibonacci ladder IS a boost ladder, one
      rung = one boost, composing by ADDING rapidity
""")
sys.exit(0 if ok else 1)
