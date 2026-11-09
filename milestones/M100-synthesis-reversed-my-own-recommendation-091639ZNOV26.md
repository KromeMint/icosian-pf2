# M100 — SYNTHESIS REVERSED MY OWN RECOMMENDATION, AND THE CHEAP BUILD WAS CHEAP BECAUSE IT WAS WRONG

`091639Z NOV 26` · follows M97 `47c961b`, M98 `d18142c`, M99 `8f52830` · all stages rc=0

---

## ⛔⛔⛔ TWO THINGS I GOT WRONG, BOTH FOUND BY MEASURING WHAT I HAD ALREADY PUSHED

### 1. THE COMMITTED RTL CARRIED NEITHER FIX THE HOST CARRIED

`gen_zharmrec.py` line 176 still read `(1 - ecc*cos(12k))**-3`:

- the **periapsis phase origin** that M97 proved wrong for any orbit with `λ₀ ≠ ω` — the
  bug that made Mercury read **6.8e+80 km** in the benchmark;
- the **`ρ⁻³` power** that M99 proved was never required.

M97 and M99 both recorded the discovery in prose and in `STATE.md`. **The generator went
out unchanged in both pushes.** ⇒ *A fix that lives only in the host is not a fix to the
build.* The RTL is now regenerated on the cross-dot basis with a real `(k,h,λ₀)` origin and
`--power` as an argument.

### 2. M99'S ARCHITECTURAL RECOMMENDATION IS **WITHDRAWN**

M99 measured that `ρ` is 5 lanes / 16 registers flat, against `ρ⁻¹`'s 23 lanes / 76
registers, and proposed forming `ρ` sparsely and inverting it with Newton — *"60 fewer
registers, at the price of 10 runtime multiplies"* — explicitly flagging the silicon cost as
**NOT MEASURED**. It is now measured, on `xck26-sfvc784-2LV-c`, OOC, `-max_dsp 0`:

| build | CLB LUT | FF | CARRY8 | DSP |
|---|---|---|---|---|
| **A — dense `ρ⁻¹`, 23 lanes / 76 reg** | **2,465** | 593 | **62** | 0 |
| B — sparse `ρ`, 5 lanes / 16 reg | 601 | 129 | 12 | 0 |
| `zrecip` NSTEP=3 (6 mult) | 5,056 | 0 | 421 | 0 |
| `zrecip` NSTEP=4 (8 mult) | 7,571 | 0 | 629 | 0 |
| `zrecip` NSTEP=5 (10 mult) | 10,086 | 0 | 837 | 0 |
| `zrecip` NSTEP=6 (12 mult) | 12,601 | 0 | 1,045 | 0 |
| **B + Newton(4), synthesised as ONE unit** | **8,160** | 129 | **640** | 0 |

**A beats B+Newton by 3.3× in LUT and 10.3× in carry chains.**

⇒ **I optimised the wrong resource.** 76 registers versus 16 is 593 FF versus 129 — nearly
free on this part. The multiplies are what cost: **~2,515 LUT per Newton step, dead
linear**, which is pure multiplier area. The combined synthesis came in at 8,160 against my
arithmetic sum of 8,172, so **there is no cross-boundary sharing to rescue it** — I measured
the combination instead of adding two numbers.

⚑⚑⚑ **AND THE POSITIVE READING, WHICH IS THE REAL RESULT: THE LATTICE'S "WASTEFUL"
23-LANE RECIPROCAL IS 3.3× CHEAPER IN SILICON THAN TEXTBOOK NEWTON DIVISION.** Dense lanes
are adds and shifts — 2,465 LUT with only 62 carry chains. I spent M97 and M99 treating the
23-lane density as the thing to fix. **It was already the right answer, and sparsity was the
wrong objective function.**

⚑ `zrecip` at NSTEP=5 is **0 DSP and 10,086 LUT** — *finder72 exactly*, which is precisely
why the standing order says **0 DSP is not a nativity test; ask whether it stayed in adds
and shifts.** Newton did not.

---

## ⛔ AND THE CORRECT BUILD IS MORE EXPENSIVE THAN THE WRONG ONE

`run_zharmrec.sh` rc=0, all stages, planted-fault control firing on every run:

| e | lanes | regs | CLB LUT | FF | CARRY8 | DSP | sim checks | planted |
|---|---|---|---|---|---|---|---|---|
| 0.0167 | 11 | 36 | 1,270 | 289 | 27 | 0 | 1,200, **0 mism** | 88 |
| 0.0934 | 18 | 58 | **1,920** | 449 | 46 | 0 | 2,040, **0 mism** | 88 |
| 0.2056 | 23 | 76 | **2,465** | 593 | 62 | 0 | 2,640, **0 mism** | 88 |

**M97 reported Mars at 1,154 LUT. The correct build is 1,920 — 1.7× more.** That 1,154 was
a periapsis-origin fit needing only 10 lanes, valid solely when `λ₀ = ω`. **The cheaper
number was cheaper because it was wrong**, and anyone reading M97's table without M100
beside it would be reading a figure for a model that does not work on a real orbit.

⚑ Against the *pair* it replaces, it still wins: one `ρ⁻¹` set covers what `ρ⁻³` and `ρ⁻⁵`
needed two dense sets to cover, and M99's identity (verified 1.522e-15) is what licenses
that.

---

## WHAT THE GENERATOR NOW ASSERTS RATHER THAN PRINTS

`gen_zharmrec.py --selftest`, rc=0:

```
self -dot (0, 0) : max |d_k - d_(-k)| = 0.000e+00  EVEN (cosines only)
cross-dot (0, 2) : max |d_k - d_(-k)| = 1.618e+00  NOT even -- carries sines
stride 1 recurrence on stride 2 dots: 6.472e+00  FIRES

      e    rho^+1   rho^+2   rho^+3   rho^-1   rho^-2   rho^-3
 0.0068         5        9       11       11       11       11
 0.0167         5        9       11       11       14       15
 0.0489         5        9       11       16       17       18
 0.0934         5        9       11       18       19       21
 0.2056         5        9       11       23       24       26
 0.5000         5        9       11       29       30       30
 => rho^1, rho^2, rho^3 are each a SINGLE value across e -- ASSERTED flat.
```

The flatness is an `assert`, not a printed observation, so a regression breaks the run.

⛔ **I also deleted `emit_tb`, `selftest` and `main` while rewriting the emitter, which left
`run_zharmrec.sh` broken and the new RTL unverified.** Caught before committing, restored,
and the reproducible is green again — but it is the second time this watch that an edit
removed the thing that would have caught the edit.

---

## ⛔ OPEN

- `zharmrec.sv` is emitted **per `(e, ω, λ₀)`**. The weights now depend on the *clock
  origin*, i.e. on the epoch state, not only on the orbit shape. That is a wider literal
  dependency than `GM`/`J2` and it is **not yet reconciled with F17's consistency layer**.
- The ABM integrator (M98) is still **host-only** — 8×6 words of past-force state the RTL
  does not carry.
- The benchmark still runs the **old** `ρ⁻³`/`ρ⁻⁵` weight path in config E; config F uses
  `ρ⁻¹` and matches it to 0.03%, but the RTL and the bench now disagree about which form is
  canonical. **Bench not yet switched.**
- Variational form not in RTL. Ephemeris error **NOT MEASURED**, unit gain. GR not carried.
  `zshadow` inert. Ten arrangements and C/P/T unbuilt. Corpus thermodynamics unread.
- **NO PAR, NO BITSTREAM, NO SILICON.**

## REPRODUCE

```bash
python3 rtl/gen_zharmrec.py --selftest                 # asserts flatness + controls
./rtl/run_zharmrec.sh 0.0167 0.0934 0.2056             # gen -> sim (+plant) -> synth
python3 rtl/gen_zharmrec.py --power 1 --recip-steps 4   # the withdrawn Newton route
```
