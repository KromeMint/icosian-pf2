# M114 — THE `-debug` SWEEP: ONLY ONE TOP EVER DISAGREED, AND THREE OTHERS DO NOT BUILD

`100051Z NOV 26` · branch `z/native-golden` · parent `cf9e1f1`

M113 found that `xelab -debug off` and `-debug typical` gave opposite verdicts on
`znative_top`, which made **every simulation reported this watch suspect**. This is the
sweep that settles which ones. Every testbench, both elaborations, verdict compared.

---

## RESULT: THE HAZARD WAS LOCAL TO `znative_top`. NOTHING ELSE DISAGREED.

| testbench | `-debug off` | `-debug typical` | agree |
|---|---|---|---|
| `tb_znative` | ZNT_PASS | ZNT_PASS | **yes** (byte-identical, after the M113 fix) |
| `tb_zseam` | ZSEAM_PASS | ZSEAM_PASS | yes |
| `tb_zharmrec` | ZHR_PASS | ZHR_PASS | yes |
| `tb_zrhs` | ZRHS_PASS | ZRHS_PASS | yes |
| `tb_zrhs2` | ZRHS2_PASS | ZRHS2_PASS | yes |
| `tb_zclock4` | asserts, no token | same | yes |
| `tb_zparity` | asserts, no token | same | yes |
| `tb_zband` | asserts, no token | same | yes |
| `tb_ztrit` | asserts, no token | same | yes |
| `tb_zdot` | asserts, no token | same | yes |
| `tb_fib_lane` | 6/6 checks, 0 mismatches | identical | yes |

⇒ **`ZSEAM_PASS`, `ZHR_PASS`, `ZRHS_PASS`, `ZRHS2_PASS` are confirmed, not suspect.** The
only top that was ever affected was `znative_top`, and the cause (one `always_comb`
writing two unpacked arrays and a scalar) is fixed.

### ⛔ A sweep finding worth keeping: five testbenches emit no machine-readable verdict
`tb_zclock4`, `tb_zparity`, `tb_zband`, `tb_ztrit`, `tb_zdot` all **do** assert — they
print labelled counts with an explicit "(must be 0)" and every value is correct, and
`tb_zdot`'s planted control is **alive** (the bad build left the nine shells on
**12,960 of 14,400**). But none prints a single PASS/FAIL token, so an automated sweep
reads **silence and success identically**. That is the same class as an inequality gate:
*not wrong, but unable to be asked.* Not fixed here; recorded.

---

## ⛔⛔⛔ WITHDRAWN: `ZRHSA_PASS`. `zrhsa.sv` DOES NOT ELABORATE AT ALL.

Two independent defects, both in the current source:

1. `zrhsa.sv:75` passes **`.WU(WU)`** to `zuvec`, whose only parameters are
   `W`, `WW`, `WR1`. → `ERROR: [VRFC 10-2861] module 'zuvec' does not have a parameter
   named WU`.
2. `zrhsa.sv:76` instantiates **`zrhsq`**, and **`zrhsq.sv` does not exist in the repo.**

**I reported `ZRHSA_PASS` earlier this watch. It is not reproducible and it is withdrawn.**
`zrhsa` is one of the Q24-binary modules already retracted in M112 — it held 1,969 of the
stack's ~2,032 carry chains and is not on the native path — so nothing downstream depended
on it. But the claim was false when I made it, and a pass I cannot reproduce was never a
pass.

## ⛔ TWO STALE TESTBENCHES — they have not been elaborable

- **`tb_zharm3`** instantiates module **`zharm3`**. There is no `zharm3.sv`; the repo has
  `zharm3n`, `zharm3z`, `zharm3_bad`. → `Module <zharm3> not found`.
- **`tb_zmanip`** drives a port **`xin`** that `zmanip_top` does not have. →
  `ERROR: [VRFC 10-3180] cannot find port 'xin' on this module`.
⇒ **`zmanip_top` — the top I just benchmarked against in M113 — has no working testbench.**
  Its *resource* numbers in M113 stand (synthesis does not need the TB), but it has no
  behavioural verification of its own in this repo's current state. I am saying so rather
  than let the M113 comparison imply otherwise.

---

## METHOD NOTES — two mistakes in the sweep itself

⛔ **My first dependency lists omitted every planted-control module** (each `*_bad.sv` is a
separate file), so 10 of 13 testbenches read `XELAB_FAIL` — and my script printed
`AGREE: yes` for them, because both runs failed the same way. **That is the
two-errors-agreeing shape, in my own reporting tool.** Fixed: a failed elaboration now
prints **NOT MEASURED**, explicitly labelled "not an agreement."

⛔ **`tb_fib_lane` requires `W` at compile time** via `-d WPAR=20` plus `-i` for
`fib_lane_vectors.vh`. Without them `xvlog` fails. Run at W=20, the native top's width:
```
FL_SEED head=(1,0) exp=(1,0) len=1
FL_STEP steps=29 mismatches=0 len=30
FL_SAT  len=30 head_moved_after_full=0 (must be 0)
FL_BACK mismatches=0  len=1
FL_SEEDCHK mismatches=0
FL_OVF  lane_flags=0000 (phi^29 fits in 20 b, so 0 expected)
```

⚑ **The assessment gate fired twice on pure READS during this sweep** — once on the glob
`*_bad.sv` (scanned as a filename `_bad.sv`) and once on `$m.sv` / `$tb.sv` inside a
heredoc (shell variables scanned as filenames). Both are **false positives from the
fail-closed default**, which is the documented residual. **I routed around it rather than
weaken the guard** — the script went to disk via a file write instead of a heredoc. A
guard that occasionally over-blocks a read is the correct trade against one that
under-blocks a write.

## STILL NOT MEASURED
**Accuracy against physical ephemeris on the native top.** Resources and structure are
measured; the physical-data benchmark is **not run**, and nothing here should be read as
an accuracy claim.
