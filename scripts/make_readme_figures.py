#!/usr/bin/env python3
"""
make_readme_figures.py: draw the two vector figures used in README.md, each in a light and a dark version.

    docs/figures/headline_{light,dark}.svg          existing model against the proposed model (final report, Table 2)
    docs/figures/pipeline_{light,dark}.svg          the modelling pipeline

Usage:
    python scripts/make_readme_figures.py

No dependencies beyond the standard library.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "docs" / "figures"
FONT = 'system-ui, -apple-system, "Segoe UI", Helvetica, Arial, sans-serif'

THEMES = {
    "light": dict(ink="#191919", ink2="#666666", grid="#e7e7e7", axis="#c2c2c2",
                  old="#8c8c8c", new="#257de0", good="#006c10", box="#f6f8fa", border="#d0d7de", arrow="#8c959f"),
    "dark":  dict(ink="#efefef", ink2="#9c9c9c", grid="#303030", axis="#474747",
                  old="#7d7d7d", new="#338ced", good="#53c556", box="#161b22", border="#3d444d", arrow="#768390"),
}

# --------------------------------------------------------------------------------------------------
# 1. Headline: existing model against the proposed model (final report, Table 2)
# --------------------------------------------------------------------------------------------------

# (label, what it stands for, existing value, proposed value, unit)
METRICS = [
    ("MAPE", "mean absolute percentage error", 171.2, 27.6, "%"),
    ("RMSE", "root mean squared error", 99504, 10089, " TL"),
    ("MAE", "mean absolute error", 51791, 8338, " TL"),
]


def fmt(v, unit):
    return (f"{v:.1f}" if unit == "%" else f"{v:,.0f}") + unit


def bar(x0, y, w, h, r, fill):
    """Bar that is square at the baseline and rounded (radius r) at the data end."""
    r = min(r, w, h / 2)
    return (f'<path d="M{x0:.1f},{y:.1f} h{w - r:.1f} a{r},{r} 0 0 1 {r},{r} v{h - 2 * r:.1f} '
            f'a{r},{r} 0 0 1 -{r},{r} h-{w - r:.1f} z" fill="{fill}"/>')


def headline(c):
    W, H = 760, 268
    TILE_W, TILE_GAP, TOP, BAR_MAX, BAR_H = 240, 20, 100, 150, 10
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         f'font-family=\'{FONT}\' role="img" aria-labelledby="t d">',
         '<title id="t">Existing income model against the proposed model</title>',
         '<desc id="d">On the held-out test set the proposed LASSO model has a MAPE of 27.6% against 171.2% for the '
         'existing model, an RMSE of 10,089 TL against 99,504 TL, and an MAE of 8,338 TL against 51,791 TL.</desc>',
         f'<text x="0" y="24" font-size="18" font-weight="600" fill="{c["ink"]}">Proposed model against the bank\'s existing income model</text>',
         f'<text x="0" y="46" font-size="13" fill="{c["ink2"]}">Prediction error on the held-out test set, in TL after converting back from log income. Lower is better.</text>',
         f'<rect x="0" y="64" width="12" height="12" rx="2" fill="{c["old"]}"/>',
         f'<text x="18" y="74.5" font-size="12" fill="{c["ink2"]}">Existing model</text>',
         f'<rect x="122" y="64" width="12" height="12" rx="2" fill="{c["new"]}"/>',
         f'<text x="140" y="74.5" font-size="12" fill="{c["ink2"]}">Proposed model (LASSO-selected linear regression)</text>']
    for i, (label, meaning, old, new, unit) in enumerate(METRICS):
        x0 = i * (TILE_W + TILE_GAP)
        drop = 100 * (1 - new / old)
        o.append(f'<text x="{x0}" y="{TOP + 12}" font-size="13" fill="{c["ink2"]}"><tspan font-weight="600" fill="{c["ink"]}">{label}</tspan>  {meaning}</text>')
        o.append(f'<text x="{x0}" y="{TOP + 52}" font-size="32" font-weight="600" fill="{c["ink"]}">{fmt(new, unit)}</text>')
        # small downward triangle + delta, in the success text colour (lower error is good)
        ty = TOP + 68
        o.append(f'<path d="M{x0},{ty} h9 l-4.5,7 z" fill="{c["good"]}"/>')
        o.append(f'<text x="{x0 + 14}" y="{ty + 8}" font-size="12.5" fill="{c["good"]}">{drop:.1f}% lower than the existing model</text>')
        # the two bars on one scale per tile
        by = TOP + 94
        o.append(bar(x0, by, BAR_MAX, BAR_H, 4, c["old"]))
        o.append(f'<text x="{x0 + BAR_MAX + 8}" y="{by + 9}" font-size="12" fill="{c["ink2"]}" style="font-variant-numeric: tabular-nums">{fmt(old, unit)}</text>')
        wn = BAR_MAX * new / old
        o.append(bar(x0, by + BAR_H + 8, wn, BAR_H, 4, c["new"]))
        o.append(f'<text x="{x0 + wn + 8:.1f}" y="{by + BAR_H + 17}" font-size="12" font-weight="600" fill="{c["ink"]}" style="font-variant-numeric: tabular-nums">{fmt(new, unit)}</text>')
    o.append(f'<text x="0" y="{H - 10}" font-size="11.5" fill="{c["ink2"]}">Source: final report, Table 2 (docs/reports/HYFGT_booklet_report.pdf).</text>')
    o.append('</svg>')
    return "\n".join(o) + "\n"


# --------------------------------------------------------------------------------------------------
# 2. Pipeline diagram
# --------------------------------------------------------------------------------------------------

BOX_H, GAP = 70, 30
ROW_Y = [8 + i * (BOX_H + GAP) for i in range(7)]

# name: (x, row, width, title, detail lines)
BOXES = {
    "extract": (200, 0, 360, "Bank extract",
                ["11,714 applications from 2025", "credit bureau, bank and e-Devlet fields"]),
    "clean":   (200, 1, 360, "Cleaning",
                ["missing-value codes, leakage columns removed,", "implausible incomes excluded"]),
    "feat":    (200, 2, 360, "Feature engineering",
                ["log income target, age and age squared,", "log limits, ratios, provincial rent"]),
    "rent":    (596, 2, 160, "Average rent", ["by province,", "81 provinces"]),
    "split":   (200, 3, 360, "Split and validation",
                ["80/20 stratified split,", "10-fold cross-validation"]),
    "linear":  (60, 4, 310, "Explainable track",
                ["OLS diagnostics, LASSO selection,", "reduced OLS with every VIF at most 10"]),
    "ml":      (390, 4, 310, "Predictive track",
                ["decision tree, random forest, k-NN,", "XGBoost, LightGBM"]),
    "compare": (200, 5, 360, "Comparison on the held-out test set",
                ["MAPE, RMSE and MAE in TL, and R²"]),
    "errors":  (60, 6, 310, "Error analysis",
                ["largest misses studied,", "consistency features added"]),
    "app":     (390, 6, 310, "Decision-support app",
                ["R Shiny, single and batch prediction", "with OLS, LASSO and LightGBM"]),
}


def pipeline(c):
    W = 760
    H = ROW_Y[-1] + BOX_H + 8
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         f'font-family=\'{FONT}\' role="img" aria-labelledby="pt pd">',
         '<title id="pt">Modelling pipeline</title>',
         '<desc id="pd">Bank extract, then cleaning, then feature engineering with provincial rent merged in, '
         'then an 80/20 split with 10-fold cross-validation, then an explainable track and a predictive track, '
         'compared on the held-out test set, leading to error analysis and a decision-support app.</desc>',
         f'<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         f'<path d="M0,0 L10,5 L0,10 z" fill="{c["arrow"]}"/></marker></defs>']

    def line(points, arrow=True):
        d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in points)
        end = ' marker-end="url(#arr)"' if arrow else ""
        o.append(f'<path d="{d}" fill="none" stroke="{c["arrow"]}" stroke-width="1.5"{end}/>')

    def mid(name):
        bx, row, w, _, _ = BOXES[name]
        return bx + w / 2

    def top(name):
        return ROW_Y[BOXES[name][1]]

    def bottom(name):
        return ROW_Y[BOXES[name][1]] + BOX_H

    # straight vertical arrows down the centre column
    for a, b in [("extract", "clean"), ("clean", "feat"), ("feat", "split")]:
        line([(mid(a), bottom(a)), (mid(b), top(b) - 2)])
    # rent table feeds feature engineering from the right
    fx, frow, fw = BOXES["feat"][0], BOXES["feat"][1], BOXES["feat"][2]
    ry = ROW_Y[frow] + BOX_H / 2
    line([(BOXES["rent"][0], ry), (fx + fw + 2, ry)])
    # split fans out to the two tracks
    for name in ("linear", "ml"):
        yj = bottom("split") + GAP / 2
        line([(mid("split"), bottom("split")), (mid("split"), yj), (mid(name), yj), (mid(name), top(name) - 2)])
    # the two tracks join into the comparison
    for name in ("linear", "ml"):
        yj = bottom(name) + GAP / 2
        line([(mid(name), bottom(name)), (mid(name), yj), (mid("compare"), yj)], arrow=False)
    line([(mid("compare"), bottom("linear") + GAP / 2), (mid("compare"), top("compare") - 2)])
    # the comparison fans out to the two outcomes
    for name in ("errors", "app"):
        yj = bottom("compare") + GAP / 2
        line([(mid("compare"), bottom("compare")), (mid("compare"), yj), (mid(name), yj), (mid(name), top(name) - 2)])

    for name, (bx, row, w, title, details) in BOXES.items():
        y = ROW_Y[row]
        o.append(f'<rect x="{bx}" y="{y}" width="{w}" height="{BOX_H}" rx="8" fill="{c["box"]}" stroke="{c["border"]}" stroke-width="1"/>')
        cx = bx + w / 2
        n = len(details)
        ty = y + (27 if n == 2 else 31)
        o.append(f'<text x="{cx}" y="{ty}" font-size="13.5" font-weight="600" text-anchor="middle" fill="{c["ink"]}">{title}</text>')
        for k, d in enumerate(details):
            o.append(f'<text x="{cx}" y="{ty + 17 + k * 15}" font-size="11.5" text-anchor="middle" fill="{c["ink2"]}">{d}</text>')
    o.append('</svg>')
    return "\n".join(o) + "\n"


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for theme, colours in THEMES.items():
        for stem, draw in (("headline", headline), ("pipeline", pipeline)):
            path = OUT / f"{stem}_{theme}.svg"
            path.write_text(draw(colours), encoding="utf-8")
            print("wrote", path.relative_to(OUT.parent.parent))
