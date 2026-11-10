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
    for ln in blk:
        f = [x.strip() for x in ln.split(",")]
        if len(f) < 9: continue
        out.append((float(f[0]), [float(f[2]), float(f[3]), float(f[4])],
                                 [float(f[5]), float(f[6]), float(f[7])]))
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
