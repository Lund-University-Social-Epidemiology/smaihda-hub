"""
hub/measure_sheet.py: measures every text block of a report sheet against its column, independent of the layout check
of hub/check_report.py (check_sheet_layout()).

New in v1.3.0 (V3 of the task of 2026-11-24): the script of the appendix of docs/maintenance/review_prompt.md (review
prompt 1.1) as a module of the toolkit, so that a review of a build and a review of an analysis measure with the release
they check. The script renders the sheet's HTML in print mode; the page is 184 mm wide by its CSS. For every text block
outside the SVG figures (cells, headings, paragraphs, notes, footer), it measures the client rects of a range over the
block's content against the block's content box (its rectangle less padding and border) and against the page. A
positive value is a protrusion in pixels, and the tolerance is 0.75 px. On the Malmö sheet of commit f447220 (before
v1.0.0) it found two cells at 5.5 px; on every sheet of v1.0.0 it found none.

Run: python -m hub.measure_sheet <absolute path of *_report_sheet.html> [...]
Exit status 1 when a text block lies beyond its column by more than 0.75 px, or when Playwright with Chromium is
missing (bash setup.sh --check names it).
"""
import os
import sys

TOLERANCE = 0.75
JS = """() => {
  const out = [];
  document.querySelectorAll('.page').forEach((pg, pi) => {
    const P = pg.getBoundingClientRect();
    pg.querySelectorAll('td, th, p, h1, h2, li, .sub, .cap, .note, footer p').forEach(el => {
      if (el.closest('svg')) return;
      const cs = getComputedStyle(el), r = el.getBoundingClientRect();
      const L = r.left + parseFloat(cs.paddingLeft) + parseFloat(cs.borderLeftWidth);
      const R = r.right - parseFloat(cs.paddingRight) - parseFloat(cs.borderRightWidth);
      const rg = document.createRange(); rg.selectNodeContents(el);
      let maxR = -1e9, minL = 1e9, n = 0; const tops = new Set();
      for (const b of rg.getClientRects()) {
        if (b.width === 0) continue;
        maxR = Math.max(maxR, b.right); minL = Math.min(minL, b.left); tops.add(Math.round(b.top)); n++;
      }
      if (!n) return;
      out.push({page: pi+1, tag: el.tagName + (el.className ? '.' + el.className : ''), text: el.textContent.trim().slice(0, 50),
                over: Math.round(Math.max(maxR - R, L - minL, maxR - P.right) * 10) / 10, lines: tops.size});
    });
  });
  return out;
}"""


def measure(paths):
    """Returns (number of text blocks beyond their column, lines of the report)."""
    from playwright.sync_api import sync_playwright
    out, bad_all = [], 0
    for f in paths:
        f = os.path.abspath(f)
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": 794, "height": 1123})
            pg.emulate_media(media="print")
            pg.goto("file://" + f)
            res = pg.evaluate(JS)
            b.close()
        bad = [r for r in res if r["over"] > TOLERANCE]
        bad_all += len(bad)
        out.append(f"{os.path.basename(f)}: {len(res)} text blocks, {sum(r['lines'] for r in res)} line fragments, "
                   f"{len(bad)} beyond their column by > {TOLERANCE} px")
        out += [f"   OVER {r}" for r in bad[:10]]
    return bad_all, out


def main(argv=None):
    paths = list(sys.argv[1:] if argv is None else argv)
    if not paths:
        print("Usage: python -m hub.measure_sheet <*_report_sheet.html> [...]", file=sys.stderr)
        return 2
    try:
        n, lines = measure(paths)
    except ImportError:
        print("measure_sheet: Playwright is not installed (bash setup.sh --check)", file=sys.stderr)
        return 1
    print("\n".join(lines))
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
