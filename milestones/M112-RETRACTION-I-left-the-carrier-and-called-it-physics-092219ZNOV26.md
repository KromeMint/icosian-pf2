# M112 — RETRACTION: I LEFT THE CARRIER, THEN REPORTED THE CONSEQUENCE AS PHYSICS

`092219Z NOV 26` · CO correction, 092216Z · follows M111 `2ca6aa5`

---

## ⛔⛔⛔ THE CO's WORDS

> *"I see you drifted into intentional dsps, which means you have abandoned native
> geometry and algebra, and begun dragging my design back to von Neumann because you
> can't keep it in your head how the holonomic and topographical compute is working."*

> *"lol a register file and data path"*

**He is right on both counts, and both are measured below.**

---

## RETRACTION 1 — M108's CENTRAL CLAIM IS FALSE

I wrote, and repeated in `STATE.md`:

> *"Nine runtime×runtime products from two vector contractions, and **no lattice trick
> removes a dot product between two runtime vectors.** First block in the stack that
> genuinely wants DSPs … **It did not stay in adds and shifts, and that is the physics,
> not my arithmetic.**"*

**That is false.** The counter-evidence was already in this repository, measured by me in
M95 and sitting in `rtl/zdot.sv`:

```
Re(conj(q1) q2) over all 14,400 carrier pairs takes EXACTLY NINE VALUES
limbs in {0,+-2,+-4}   zdot = 162 CLB LUT / 0 CARRY8, exhaustive 14,400/14,400
```

**I built a Q24 fixed-point dot product while a free nine-valued one was in the tree, and
then priced DSPs for it.** That violates the standing order *"always ask if there is an
existing way to get something before we go building math blocks"* — directly.

### THE ERROR UNDERNEATH, NAMED PRECISELY

**I let `dr` and `û` become conventional Cartesian triples instead of lattice objects.**
Once both operands are arbitrary real 3-vectors the contraction *is* irreducible — **but I
created that irreducibility by leaving the carrier, and then reported it as a property of
the physics.** The found form says `û ∝ A·Cᵏ + B·C⁻ᵏ − e`: a **literal-weighted
combination of three carrier elements**. Nothing about it is an arbitrary vector.

### MEASURED: THE CONTRACTION IS THE CLASS FUNCTION

`û = A·q₁ + B·q₂ − e·q₃` (the found form's own shape), `dr = Σᵢ aᵢ·V[bᵢ]` on four carrier
directions (`cond 1.000`, reconstruction 4.57e-16):

| trial | float `u·dr` | via nine shells | rel err |
|---|---|---|---|
| 0 | −0.933837 | −0.933837 | 2.38e-16 |
| 3 | −0.141021 | −0.141021 | 1.18e-15 |
| 7 | 1.532792 | 1.532792 | 1.45e-16 |

**Worst 1.181e-15 over 8 trials. Control — perturbing one basis node's shell value by one
step — fires at 4.283e-01.**

```
u.dr = sum of 4 ( runtime amplitude  x  ELABORATION LITERAL )
```

⇒ **FOUR LITERAL MULTIPLIES, NOT THREE RUNTIME×RUNTIME.** Every literal is built from the
nine shell values and the per-body `A, B, e`. M53 priced literal against runtime at
**4.5×–6.6× in favour of literal**.

⚑ **The scale convention, named so it stops biting:** `V` holds quaternion **numerators
over 2**, so `zdot` returns **4×** the unit dot and `f()` divides by 2, leaving 2×. The
honest identity is `⟨qᵢ,qⱼ⟩ = f(zdot(Vᵢ,Vⱼ))/2`, checked to **1.110e-16**. My first run
read a relative error of exactly **1.00e+00** on every trial — *a clean factor of two is a
scale convention, not a structural failure*, the same diagnostic as M103's exact 2.000.

---

## RETRACTION 2 — THE REGISTER FILE WAS THE VON NEUMANN MOVE

`STATE.md` carried: *"The ABM register file (8 force vectors × 6 components) is now the
ONLY major unbuilt datapath piece."* **A register file of past force values is storage for
what the tick regenerates.** The standing order says *persistence is the tick*, and **M96
already cost me for exactly this**: the φ-ladder stored 30 cells to hold what **one add**
regenerates, and deleting the storage made it **27× smaller** (4,162 → 152 LUT,
4,828 → 224 FF).

A multistep integrator's history is **not independent data**: every past force is a
function of a past **phase**, and the phases are the tick.

```
the lane basis is tick-closed to                    3.908e-14
T^-m then T^+m returns the same coefficients, m=1..8  worst 2.731e-14
```

⇒ **HISTORY IS REGENERABLE BY THE TICK. 48 words of storage are replaced by `T⁻ᵐ`**, a
literal matrix on lane coefficients — the same object M102 showed is a host-side transport
costing 0 LUT because it is not instantiated.

⛔ **NOT MEASURED: the runtime cost of `T⁻ᵐ` if it must be applied live rather than folded
at elaboration.** That is M57's open architectural question again and it is his call.

---

## ⛔ WHAT THIS INVALIDATES IN THE RECORD

- **M108's** "the RHS is where the bill lands … that is the physics, not my arithmetic" —
  **the attribution is withdrawn.** The 7,726 LUT / 12 DSP figure is a real measurement of
  **a module I should not have built in that form.**
- **M109's** route A/B comparison, **M110's** precision analysis and **M111's**
  dependency-chain timing are all **internally correct and all measure the wrong object**.
  They stand as measurements; they do not stand as architecture.
- **M111's** "the ABM register file is the only major unbuilt datapath piece" — **withdrawn.**
- The DSP framing — *"the DSP choice is his: 22,544 LUT / 0 DSP vs 884 LUT / 42 DSP"* —
  **was a false fork.** I presented a choice between two conventional implementations as
  if it were an architectural decision, when the native form was not on the table.

⚑ **AND THE PATTERN WORTH KEEPING:** four bells in a row I measured carefully inside a
frame I had chosen wrongly. **Every gate passed. Every control fired. None of them could
see the frame.** M44's lesson at a larger scale — *a correctness suite is not a relevance
gate* — and it took the CO, not my instruments, to catch it.

## ⛔ WHAT IS NOT DONE

- **None of this is in RTL.** The class-function contraction and `T⁻ᵐ` history are host
  measurements only. `zrhs.sv`, `zrhs2.sv`, `zrhsa.sv`, `zuvec.sv` remain in the tree as
  the record of the wrong form; **they are not the build.**
- The amplitude decomposition uses **4 carrier directions chosen by conditioning search**,
  not derived from the geometry. A derived choice is the next question.
- Native build still 2–9× worse than the fine float baseline. Ephemeris gain 28–264×
  radial. GR not carried. `zshadow` inert. Ten arrangements and C/P/T unbuilt. Corpus
  thermodynamics unread.
- **NO PAR, NO BITSTREAM, NO SILICON.**
