"""
hub/keys.py: the {key|spec} syntax, the formatting of numbers, and render() of a key of a locked results file.

Starts from manuscript/template/ms_keys.py and lib/vtfmt.py (VT package v1.9.1). Nothing here computes a
result: a key is looked up in <ID>_results_locked.json and written by its spec.

A key is written {key|spec}. The key is a scalar key of the locked file (for example fv.VPC_ASD_c), a field
of its metadata (meta.engine.version), an array path (arrays.areas.fv[cntry=AB].p, arrays.table1.fv[area=1].pct.sex.2,
arrays.examples.fv.table3.cells[cntry=M].gamma) or a text of the spec (spec.area.plural). The spec says how the
value is written:

  n            count with thousands separator                     2,665,119
  0 to 4       fixed decimals                                     16.48
  0% to 4%     fixed decimals and a percent sign                  16.5%
  +1, +1%      as above, with the sign of the value               +1.9
  ci1          value and interval                                 74.5 (70.9 to 77.6)
  ci1%         value with percent sign and interval               74.5% (70.9 to 77.6)
  CI1%         the same with the confidence level named           74.5% (95% CI 70.9 to 77.6)
  t            text as stored                                     Stockholm
  period       a stored period; YYYY-MM as month and year         July 2025
  date         a stored YYYY-MM-DD                                17 September 2026
  stratum      sociodemographic stratum in words, from its id     women aged 18–34
  stratumlab   sociodemographic stratum label, from its id        Women, 18–34
  aplist       a stored list "Area period, ..." in words          Blekinge November 2025 and Västerbotten July 2026

Adaptations (each change from the VT programs):
  K1. The locked file is given (load()), not read from a fixed path at import.
  K2. The specs sd, sdlab and mlist become stratum, stratumlab and aplist. The words of a stratum come from the
      spec: the text of each category (category field text, default its display label in lower case), in the
      order of the dimensions, joined by spaces (VT: "women aged 18–34" built from the sex-age label). The
      label of a stratum is the display labels joined by ", ", as in hub/derived.py. The spec age is removed:
      it named a category of one dimension of the VT design.
  K3. month becomes period: a stored YYYY-MM is written as month and year, any other period as stored.
  K4. The fraction fields of the arrays that are written in percent with a percent sign or an interval are
      those of the hub's arrays (FRACTION_FIELDS), area for region.
  K5. sv_key() (Swedish alphabetical order) and the constants of the VT phases are removed; the order of areas
      comes from the spec.
  K6. Array paths may name a nested array (arrays.examples.fv.table3.cells[...]) and a nested field after the selection
      (pct.sex.2, periods.2025-07.n), for the tables of the full report (hub/tables.py). The fraction fields are those
      of the hub's arrays: pstar, expected, Delta, d, crude, gamma_se, gammaprime, tick, dist_tick, p_sm and p_re added.
  K7. spec.<path> reads a text of the spec (a category label, the area plural), given to Results(), so that a label
      that holds digits (an age band) is written through a key and the checks set it aside as text. Only the spec t
      is allowed for it.
  K8. v1.1.0, item 6: the Swedish report sheet. num(), n0() and render() take lang; sv writes a decimal comma, a
      non-breaking space between the groups of thousands and before the percent sign (16,5 %, 2 665 119), the Unicode
      minus as in English, the months in lower case (juli 2025, 17 september 2026); stratum_texts() gives the Swedish
      words of the strata from the spec. English is the default, and every English form is unchanged.
  K9. v1.6.0 (task item 1.1; D3 of the plan): a path segment after the selection may hold an en dash, so that a period
      written 2011–2013 gives the key arrays.tableA.nst[area=1].periods.2011–2013.n (before, KEY did not match it and the
      key was left unrendered). CITATION is the one form of a temporary citation, {Author, Year} or several joined by
      semicolons; hub/check_report.py C34 refuses every other text in braces left in a rendered text, and the checks set
      aside only this form (before, every text in braces).
Unchanged: the scalar and meta keys, the selection syntax, the number formats of num() (thousands separator, Unicode
minus, negative zero written 0) and fill().
"""
import json
import math
import re

KEY = re.compile(r"\{([A-Za-z][\w.]*(?:\[[^\]\s]*\])?(?:\.[\w\-–]+)*)\|([^{}\s]+)\}")      # K9: the en dash
PATH = re.compile(r"arrays\.([\w.]+)\[([^\]]*)\]\.([\w.\-–]+)$")
_CITE1 = r"[^{}|,;]+,\s*(?:\d{4}[a-z]?|submitted|in press)"
CITATION = re.compile(r"\{\s*" + _CITE1 + r"(?:\s*;\s*" + _CITE1 + r")*\s*\}")              # K9: {Author, Year}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]
MONTHS_SV = ["januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti", "september", "oktober", "november",
             "december"]                                                     # K8: the months of a Swedish report sheet
NBSP = "\u00a0"                                                              # K8: the space of a Swedish number
FRACTION_FIELDS = {"p", "p_lo", "p_hi", "EAR", "gap", "ARD", "delta", "deltaprime", "gamma", "share", "share_published",
                   "total_share",
                   "pstar", "expected", "Delta", "d", "crude", "gamma_se", "gammaprime", "tick", "dist_tick", "p_sm", "p_re"}
MINUS = "−"
EN = "–"
SPECS = ["n", "0", "1", "2", "3", "4", "0%", "1%", "2%", "3%", "4%", "+0", "+1", "+2", "+3", "+4", "+1%", "+2%",
         "ci0", "ci1", "ci2", "ci1%", "ci2%", "CI1%", "CI2%", "t", "period", "date", "stratum", "stratumlab", "aplist"]


def num(x, d=1, sign=False, minus=True, lang="en"):
    """Fixed decimals, thousands separator, Unicode minus, optional plus sign; negative zero shown as 0. K8: lang sv writes
    the Swedish form, a decimal comma and a non-breaking space between the groups of thousands (2 665 119, 16,5)."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a" if lang == "en" else "u.u."
    s = f"{x:,.{d}f}"
    if s.lstrip("-").strip("0.,") == "":
        s = s.lstrip("-")
    if sign and not s.startswith("-") and s.strip("0.,") != "":
        s = "+" + s
    if lang == "sv":
        s = s.replace(",", NBSP).replace(".", ",")
    return s.replace("-", MINUS) if minus else s


def pct_sign(lang="en"):
    """K8: the percent sign after a number, with a non-breaking space in Swedish (16,5 %)."""
    return "%" if lang == "en" else NBSP + "%"


def month_name(m, lang="en"):
    """K8: the name of month m (1 to 12), lower case in Swedish."""
    return (MONTHS if lang == "en" else MONTHS_SV)[int(m) - 1]


def n0(x, lang="en"):
    return num(x, 0, lang=lang)


class Results:
    """A locked results file and the words of its strata (K1, K2)."""

    def __init__(self, res, spec=None):
        self.res = res
        self.spec = spec
        self.S = res["scalars"]
        self.A = res["arrays"]
        self.labels = {int(k): v for k, v in json.loads(self.S["sd.labels"]["value"]).items()} if "sd.labels" in self.S else {}
        self.words = {int(k): v for k, v in json.loads(self.S["sd.words"]["value"]).items()} if "sd.words" in self.S else {}

    def lookup(self, key):
        """(value, lo, hi) of a key. lo and hi are None where the key has no interval."""
        if key.startswith("meta."):
            v = self.res["meta"]
            for part in key[5:].split("."):
                v = v[part]
            return v, None, None
        if key.startswith("spec."):                      # K7
            if self.spec is None:
                raise KeyError(f"{key}: no spec given to Results()")
            v = self.spec
            for part in key[5:].split("."):
                v = v[int(part)] if isinstance(v, list) else v[part]
            return v, None, None
        m = PATH.match(key)
        if m:
            prefix, sel, field = m.groups()                # K6
            node, parts = self.A, prefix.split(".")
            while parts:                                   # a name may hold a dot (arrays.re.fv.strata)
                for j in range(len(parts), 0, -1):
                    name = ".".join(parts[:j])
                    if isinstance(node, dict) and name in node:
                        node, parts = node[name], parts[j:]
                        break
                else:
                    raise KeyError(f"{key}: no array {prefix} in the locked file")
            cond = dict(x.split("=", 1) for x in sel.split(";")) if sel else {}
            hits = [e for e in node if all(str(e[k]) == x for k, x in cond.items())]
            if len(hits) != 1:
                raise KeyError(f"{key}: {len(hits)} matches in the locked file")
            e = hits[0]
            v = e
            for part in field.split("."):
                v = v[part]
            lo = e.get(field + "_lo") if field == "p" else None
            hi = e.get(field + "_hi") if field == "p" else None
            return v, lo, hi
        if key not in self.S:
            raise KeyError(f"{key}: not in the locked file")
        s = self.S[key]
        return s["value"], s.get("lo"), s.get("hi")

    def render(self, key, spec, lang="en"):
        """Returns (text, numbers): the text written and the list of number strings it contains. K8: lang sv writes the
        Swedish forms of the numbers, the months, the periods and the dates (the report sheet in Swedish)."""
        val, lo, hi = self.lookup(key)
        pm = PATH.match(key)
        scale = 100.0 if (pm and pm.group(3).split(".")[-1] in FRACTION_FIELDS) else 1.0
        if key.startswith("spec.") and spec != "t":
            raise ValueError(f"{key}: a text of the spec is written with the spec t only")
        if spec == "t":
            return str(val), []
        if spec == "period":
            s = str(val)
            if re.fullmatch(r"\d{4}-\d{2}", s):
                return f"{month_name(s[5:7], lang)} {s[:4]}", []
            return s, []
        if spec == "date":
            s = str(val)
            return f"{int(s[8:10])} {month_name(s[5:7], lang)} {s[:4]}", []
        if spec == "aplist":
            items = []
            for it in str(val).split(", "):
                m = re.fullmatch(r"(.*) (\d{4})-(\d{2})", it)
                items.append(f"{m.group(1)} {MONTHS[int(m.group(3)) - 1]} {m.group(2)}" if m else it)
            return (", ".join(items[:-1]) + " and " + items[-1]) if len(items) > 1 else items[0], []
        if spec == "stratumlab":
            return self.labels[int(val)], []
        if spec == "stratum":
            return self.words[int(val)], []
        if spec == "n":
            s = n0(float(val), lang)
            return s, [s]
        m = re.fullmatch(r"(\+?)([0-4])(%?)", spec)
        if m:
            s = num(float(val) * scale, int(m.group(2)), sign=bool(m.group(1)), lang=lang)
            return s + (pct_sign(lang) if m.group(3) else ""), [s]
        m = re.fullmatch(r"(ci|CI)([0-4])(%?)", spec)
        if m:
            if lo is None or hi is None:
                raise KeyError(f"{key}: no interval stored, spec {spec} not possible")
            d, pc = int(m.group(2)), m.group(3)
            a, b, c = (num(float(x) * scale, d) for x in (val, lo, hi))
            level = "95% CI " if m.group(1) == "CI" else ""
            return f"{a}{pc} ({level}{b} to {c})", [a, b, c]
        raise ValueError(f"unknown spec {spec!r} for {key}")

    def fill(self, text, log):
        """Replaces every {key|spec} in text. log collects (key, spec, written, numbers)."""
        def sub(m):
            written, numbers = self.render(m.group(1), m.group(2))
            log.append((m.group(1), m.group(2), written, numbers))
            return written
        return KEY.sub(sub, text)


def load(path):
    with open(path, encoding="utf-8") as f:
        return Results(json.load(f))


def stratum_texts(spec, lang="en"):
    """K2: the label and the words of every sociodemographic stratum, from the spec. K8: lang sv, from the Swedish words
    of the categories (categories[].sv.display and .text, required with report_language sv)."""
    from hub import spec as specmod
    labels, words = {}, {}
    for labs, v in specmod.sociodem_index(spec).items():
        disp, txt = [], []
        for d, lab in zip(spec["sociodemographic"], labs):
            c = next(c for c in d["categories"] if c["label"] == lab)
            if lang == "sv":
                disp.append(str(c["sv"]["display"]))
                txt.append(str(c["sv"]["text"]))
                continue
            disp.append(str(c.get("display", c["label"])))
            txt.append(str(c.get("text", str(c.get("display", c["label"])).lower())))
        labels[v["sd"]] = ", ".join(disp)
        words[v["sd"]] = " ".join(txt)
    return labels, words
