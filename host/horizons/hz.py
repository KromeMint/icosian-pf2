#!/usr/bin/env python3
"""hz.py -- parse JPL Horizons VECTORS CSV. Frame is CHECKED, not assumed."""
import re, sys
def load(path, centre="Center body name: Sun (10)"):
    """Parse a Horizons VECTORS CSV with the frame VERIFIED, not assumed.

    ⛔ `centre` DEFAULTS TO THE SUN'S BODY CENTRE, so every pre-existing caller is
       byte-identical. A different centre must be NAMED AT THE CALL SITE -- there is
       deliberately NO way to skip the check.
    ⚑ This argument exists because the guard FIRED ON ME (100430Z): I tried to load
       ssb_199.txt to test whether the Sun's barycentric motion explains the residuals and
       got "FRAME CHECK FAILED ... missing 'centre'". That is the guard doing its job --
       barycentric-vs-body-centre has already cost this project 68-3701x (M91), and a frame
       difference masquerading as an orbital error is the M22 error class.
    ⛔ WHAT I DID NOT DO: add a skip flag or drop the centre from the required list. Either
       turns a guard into a suggestion. An allowlist of what is EXPECTED is auditable; an
       escape hatch is not.
    """
    txt = open(path).read()
    # ⛔ VERIFY THE FRAME. A silent frame change is the M22 error class.
    need = [(centre, "centre"),
            ("Center-site name: BODY CENTER", "site"),
            ("Ecliptic of J2000.0", "plane"),
            ("Output units    : KM-S", "units"),
            ("TDB", "timescale")]
    for s, what in need:
        if s not in txt:
            raise SystemExit(f"FRAME CHECK FAILED in {path}: missing {what!r} ({s!r})")
    blk = txt.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()
    out = []
    # ---- format A: CSV. JDTDB, Date, X, Y, Z, VX, VY, VZ,  => 9 comma fields.
    for ln in blk:
        f = [x.strip() for x in ln.split(",")]
        if len(f) < 9: continue
        out.append((float(f[0]), [float(f[2]), float(f[3]), float(f[4])],
                                 [float(f[5]), float(f[6]), float(f[7])]))
    if out:
        return out

    # ---- format B: LABELLED blocks. Added 100630Z because the CSV path went EMPTY.
    # ⛔⛔ MEASURED, with the control that matters: re-fetching MERCURY (199) -- a body
    #   whose ON-DISK file has 9 CSV fields and parses fine -- returned only 3 fields
    #   TODAY, with the same script and the same parameters. So it was NEVER my request
    #   and NEVER the body: CSV_FORMAT='YES' currently drops the vector columns
    #   SERVER-SIDE. CSV_FORMAT='NO' returns them, and the values match the on-disk
    #   file's first line digit for digit (-9.474762662376745E+06 ...).
    # ⛔ I had already blamed the BODIES twice (699 -> 6, 899 -> 8) before running that
    #   control. A body-selection trap is real (M123: 399 vs 3) and it primed me to
    #   reach for it again. THE CONTROL IS RE-FETCHING SOMETHING THAT ALREADY WORKS.
    # ⚑ The frame check above is UNCHANGED and still runs first, on both formats.
    #     2458849.500000000 = A.D. 2020-Jan-01 00:00:00.0000 TDB
    #      X =-9.47E+06 Y =-6.89E+07 Z =-4.76E+06
    #      VX= 3.84E+01 VY=-4.15E+00 VZ=-3.87E+00
    jd = None
    pos = None
    num = r"([-+0-9.Ee]+)"
    for ln in blk:
        m = re.match(r"\s*([0-9.]+)\s*=\s*A\.D\.", ln)
        if m:
            jd = float(m.group(1)); pos = None; continue
        m = re.match(r"\s*X\s*=\s*" + num + r"\s+Y\s*=\s*" + num + r"\s+Z\s*=\s*" + num, ln)
        if m:
            pos = [float(m.group(i)) for i in (1, 2, 3)]; continue
        m = re.match(r"\s*VX\s*=\s*" + num + r"\s+VY\s*=\s*" + num + r"\s+VZ\s*=\s*" + num, ln)
        if m and jd is not None and pos is not None:
            out.append((jd, pos, [float(m.group(i)) for i in (1, 2, 3)]))
            jd = None; pos = None
    # ⛔ AN EMPTY RETURN IS A SILENT FAILURE. hz.load used to hand back [] when the
    #   columns did not match, the frame check having passed -- and the caller died with
    #   IndexError on d[0] instead of being told the parse failed. Refuse instead.
    if not out:
        raise SystemExit(f"PARSE FAILED in {path}: frame checked OK but NO states parsed "
                         f"(neither CSV nor labelled format matched)")
    return out
if __name__ == "__main__":
    for p in sys.argv[1:]:
        d = load(p)
        print(f"{p}: {len(d)} states, JD {d[0][0]:.1f}..{d[-1][0]:.1f} "
              f"({(d[-1][0]-d[0][0])/365.25:.2f} yr), frame CHECKED")

import os as _os, sys as _sys
def _host_root():
    """Put the repo's host/ on sys.path regardless of this file's depth. The new repo
    flattened guidance/*.py into host/ while mars/ and horizons/ stayed nested, so a
    module like tg_pair_inclined sits one level ABOVE its importer. Running the stack
    standalone is what found this -- copying files is not porting them."""
    d = _os.path.dirname(_os.path.abspath(__file__))
    for _ in range(5):
        if _os.path.basename(d) == "host":
            return d
        if _os.path.isdir(_os.path.join(d, "host")):
            return _os.path.join(d, "host")
        d = _os.path.dirname(d)
    return None
_h = _host_root()
if _h and _h not in _sys.path:
    _sys.path.insert(0, _h)
    for _sub in ("mars", "horizons", "exact", "clock", "threebody"):
        _p = _os.path.join(_h, _sub)
        if _os.path.isdir(_p) and _p not in _sys.path:
            _sys.path.insert(0, _p)
