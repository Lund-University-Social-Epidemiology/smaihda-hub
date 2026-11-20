"""
Unit test of hub/spec.py: validation of the golden VT spec, the strata coding, and locking.
A spec changed after locking must be caught (planted error of the build prompt, step 3.8).
Run: python tests/unit/test_spec.py
"""
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from hub import spec as S  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append((name, ok, detail))


src = os.path.join(ROOT, "tests", "golden_vt", "spec.yaml")
sp = S.load(src)
check("golden VT spec validates", True)
idx = S.sociodem_index(sp)
check("strata_sociodem_id: men 1-6, women 7-12",
      idx[("Män", "0-17")]["sd"] == 1 and idx[("Män", "80+")]["sd"] == 6 and idx[("Kvinnor", "0-17")]["sd"] == 7
      and idx[("Kvinnor", "80+")]["sd"] == 12)
check("strata_global_id multiplier 100 for 12 strata", S.global_multiplier(sp) == 100)
# invalid alias and bad level are refused
bad = dict(sp, outcomes=[dict(sp["outcomes"][0], alias="FV1")], level="draft")
try:
    S.validate(bad, os.path.dirname(src))
    check("invalid alias and level refused", False, "no error")
except S.SpecError as e:
    check("invalid alias and level refused", "alias" in str(e) and "level" in str(e), str(e))
# locking: a copy beside the data path so that relative paths still resolve
tmpd = tempfile.mkdtemp(dir=os.path.dirname(src))
try:
    cp = os.path.join(tmpd, "spec.yaml")
    with open(src, encoding="utf-8") as f:
        txt = f.read().replace("../../data/", "../../../data/")
    with open(cp, "w", encoding="utf-8") as f:
        f.write(txt)
    S.load(cp)
    S.lock(cp)
    S.check_lock(cp)
    check("locked spec passes the lock check", True)
    with open(cp, "a", encoding="utf-8") as f:
        f.write("# changed after locking\n")
    try:
        S.check_lock(cp)
        check("spec changed after locking is caught", False, "not caught")
    except S.SpecError:
        check("spec changed after locking is caught", True)
finally:
    shutil.rmtree(tmpd)

nfail = 0
for name, ok, detail in results:
    print(("PASS " if ok else "FAIL ") + name + ("" if ok or not detail else f": {detail}"))
    nfail += not ok
print(f"unit/test_spec: {len(results) - nfail} of {len(results)} checks passed")
sys.exit(1 if nfail else 0)
