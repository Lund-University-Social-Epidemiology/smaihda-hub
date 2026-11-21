"""
The comparison of the random-effects values in the golden VT tests (Johan, 2026-11-21, decision a, after golden run
44905918253 on the GitHub runner).

glmer (bobyqa, nAGQ 7; hub/re_compare.R with compare_re() of the ESS SI-4b) stops at a convergence tolerance, and a
processor with another floating-point path stops a little elsewhere: on the runner the model estimates differed from
VT by relative differences of about 2e-7. Digits beyond the tolerance of the optimiser carry no information. The rule,
set before the remaining differences were inspected and resting on the convergence of the optimiser, not on the
observed differences:

  - Every simple-means value is compared with ==, the re.* keys that are simple means included (SIMPLE_MEANS).
  - A value that comes from the glmer fits, or is derived from them (GLMER: the model estimates, the predictions and
    their classification, and the differences from the simple means; in the arrays re the field p_re), passes when
    (1) it is identical to VT when both are rounded to the precision at which the full report and its tables print it
        (PRINTED; the report sheet prints no re.* key, and a value that no report prints has no printed precision),
    and
    (2) |hub - VT| <= 1e-5 x max(|hub|, |VT|), with an absolute floor of 1e-12.
  - The keys under rule (2) are fixed by pattern, not by whether they differ. A re.* key in neither pattern fails.
  - The README test compares its locked results with those of test_results on the same machine with ==.

PRINTED is taken from the keys file of the golden VT full report (key and spec of every written number);
tests/readme_run/test_readme.py checks it against the keys file of its own run, so that it cannot go stale.
"""
import math
import re

from hub import keys as keysmod

REL, FLOOR = 1e-5, 1e-12
SIMPLE_MEANS = re.compile(r"^(?:fv|tr)\.re\.(?:strata|area)\.(?:AUC_sm|K|sm\.[A-Za-z_]+)$")
GLMER = re.compile(
    r"^(?:(?:fv|tr)\.re\.(?:(?:strata|area)\.(?:tau2|icc_latent|icc_band|mor|VPC_re|AUC_re|auc_diff|absdiff_max|"
    r"absdiff_mean|atten_max|atten_max_n|atten_mean|compress|cls_maxdiff|same_classification|re\.[A-Za-z_]+)|"
    r"VPC_re_minus_VPCstar)|re\.(?:auc_diff_max|cls_diff_max))$")
GLMER_ARRAY_FIELDS = {"p_re"}
# key without the outcome prefix -> spec at which the full report and its tables print it ("dmax": the fewest
# decimals, from 2 to 4, that show a digit other than zero; hub/report_full.Report.dmax)
PRINTED = {"re.strata.AUC_re": "2", "re.strata.VPC_re": "2", "re.strata.atten_max": "2", "re.strata.atten_max_n": "n",
           "re.strata.atten_mean": "2", "re.strata.compress": "1", "re.strata.icc_latent": "1", "re.strata.re.FN": "n",
           "re.strata.re.flag": "n", "re.strata.re.max": "2", "re.strata.re.min": "2", "re.strata.re.ppv": "1",
           "re.strata.re.range": "2", "re.strata.re.sd": "2", "re.strata.re.sens": "1", "re.strata.re.spec": "1",
           "re.strata.tau2": "3", "re.auc_diff_max": "dmax", "re.cls_diff_max": "dmax"}


def bare(key):
    return re.sub(r"^(?:fv|tr)\.", "", key)


def kind(key):
    """'glmer', 'simple' or None (not a re.* key); raises for a re.* key in neither pattern."""
    if GLMER.match(key):
        return "glmer"
    if SIMPLE_MEANS.match(key):
        return "simple"
    if key.startswith("re.") or ".re." in key:
        raise KeyError(f"{key}: a key of the random-effects comparison in neither pattern of re_tolerance.py")
    return None


def dmax_spec(v):
    return next((str(d) for d in (2, 3, 4) if round(abs(v), d) != 0), "4")


def render(v, spec):
    """The string a report writes for v at spec (hub/keys.py formatters)."""
    if v is None or not isinstance(v, (int, float)) or isinstance(v, bool):
        return repr(v)
    if spec == "n":
        return keysmod.n0(float(v))
    return keysmod.num(float(v), int(dmax_spec(v) if spec == "dmax" else spec))


def num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def rel_diff(a, b):
    m = max(abs(a), abs(b))
    return 0.0 if m == 0 else abs(a - b) / m


def within(a, b):
    """Rule (2) for one value; non-numbers and None must be equal, NaN equals NaN."""
    if num(a) and num(b):
        if math.isnan(a) or math.isnan(b):
            return math.isnan(a) and math.isnan(b)
        return abs(a - b) <= max(REL * max(abs(a), abs(b)), FLOOR)
    return a == b


class Tally:
    """The glmer values compared under rules (1) and (2)."""

    def __init__(self):
        self.compared = self.differ = self.printed = 0
        self.max_rel = 0.0
        self.max_rel_at = None
        self.beyond = []            # rule (2) fails
        self.print_changes = []     # rule (1) fails
        self.differing = []         # keys or paths that differ at all

    def value(self, where, h, v, spec=None):
        self.compared += 1
        if num(h) and num(v) and not (math.isnan(h) or math.isnan(v)):
            if h != v:
                self.differ += 1
                self.differing.append(where)
                r = rel_diff(h, v)
                if r > self.max_rel:
                    self.max_rel, self.max_rel_at = r, where
        elif h != v and not (num(h) and num(v) and math.isnan(h) and math.isnan(v)):
            self.differ += 1
            self.differing.append(where)
        if not within(h, v):
            self.beyond.append((where, h, v))
        if spec is not None:
            self.printed += 1
            if render(h, spec) != render(v, spec):
                self.print_changes.append((where, render(h, spec), render(v, spec)))

    def ok(self):
        return not self.beyond and not self.print_changes

    def summary(self):
        at = f" ({self.max_rel_at})" if self.max_rel_at else ""
        return (f"{self.compared} glmer values compared ({self.printed} printed in the reports), {self.differ} differ "
                f"from VT, largest relative difference {self.max_rel:.1e}{at}, {len(self.beyond)} beyond 1e-5, "
                f"{len(self.print_changes)} changed at the printed precision")
