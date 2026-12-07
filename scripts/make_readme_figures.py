#!/usr/bin/env python3
"""
make_readme_figures.py: draw the figures used in README.md and docs/methodology.md.

Drawn from the numbers in the short report (docs/reports/HYFGT_booklet_report.pdf):

    docs/figures/hero.svg        title card with the headline result (Table 2)
    docs/figures/models.svg      the seven models under 10-fold cross-validation (Table 1)
    docs/figures/pipeline.svg    the six steps of the pipeline
    docs/social-preview.png      the title card as a 1280 x 640 image for the repository's social preview

Built from existing images, only when --frame is given (see frame_all for the expected file names):

    docs/figures/*.png           charts exported from the reports, set on the same card as the figures above
    docs/figures/app*.png        the decision-support app: the prediction page in a window frame, and the result area
    docs/figures/cover_*.png     first pages of the reports, used as thumbnails

Usage:
    python scripts/make_readme_figures.py
    python scripts/make_readme_figures.py --frame DIR_WITH_EXPORTED_CHARTS

Needs rsvg-convert (librsvg) and the Inter typeface (https://rsms.me/inter, SIL Open Font License) installed.
--frame also needs Pillow and pdftoppm. Text is converted to outlines, so the figures look the same everywhere.
"""
import argparse
import base64
import io
import re
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "figures"
REPORTS = ROOT / "docs" / "reports"

W = 960          # every figure is drawn 960 units wide
PAD = 48
DISPLAY, TEXT = "Inter Display", "Inter"

C = dict(
    bg0="#091220", bg1="#11213a",          # card surface, top left to bottom right
    panel="#132440", line="#243754",       # raised panel and hairlines
    ink="#f1f5f9", ink2="#a9b6c9", ink3="#788aa5",
    green="#29b866", green_hi="#4ade80",   # marks, and display text on the dark surface
    slate="#8493ab",                       # the existing model, as neutral context
)


# --------------------------------------------------------------------------------------------------
# Drawing helpers
# --------------------------------------------------------------------------------------------------

def t(x, y, s, size=14, weight=400, fill=None, anchor="start", family=TEXT, track=0):
    """One line of text. `s` may contain <tspan> markup, so plain strings are escaped by the caller via e()."""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    ls = f' letter-spacing="{track}"' if track else ""
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-weight="{weight}" font-size="{size}" '
            f'fill="{fill or C["ink"]}"{a}{ls}>{s}</text>')


def e(s):
    return escape(s)


def caps(x, y, s, fill=None, anchor="start", size=11):
    return t(x, y, e(s.upper()), size, 600, fill or C["ink3"], anchor, track=round(size * 0.16, 2))


def hline(y, x1=PAD, x2=W - PAD):
    return f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{C["line"]}" stroke-width="1"/>'


def bar(x, y, w, h, fill, opacity=1.0):
    """Horizontal bar: square at the baseline, rounded at the data end."""
    r = min(4, w, h / 2)
    op = f' fill-opacity="{opacity}"' if opacity < 1 else ""
    return (f'<path d="M{x},{y} h{w - r:.1f} a{r},{r} 0 0 1 {r},{r} v{h - 2 * r:.1f} '
            f'a{r},{r} 0 0 1 -{r},{r} h-{w - r:.1f} z" fill="{fill}"{op}/>')


def card(h, body, w=W, radius=20, glow=(0.84, 1.08, 0.66, 0.30)):
    """The shared surface: dark navy, a soft green light from one corner, a hairline edge."""
    gx, gy, gr, ga = glow
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{C["bg0"]}"/><stop offset="1" stop-color="{C["bg1"]}"/></linearGradient>
<radialGradient id="glow" cx="{gx}" cy="{gy}" r="{gr}"><stop offset="0" stop-color="{C["green"]}" stop-opacity="{ga}"/><stop offset="1" stop-color="{C["green"]}" stop-opacity="0"/></radialGradient>
</defs>
<rect width="{w}" height="{h}" rx="{radius}" fill="url(#bg)"/>
<rect width="{w}" height="{h}" rx="{radius}" fill="url(#glow)"/>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{max(radius - 0.5, 0)}" fill="none" stroke="#ffffff" stroke-opacity="0.08"/>
{body}
</svg>'''


def outline(svg):
    """Convert text to outlines with librsvg and trim the coordinates to two decimals."""
    out = subprocess.run(["rsvg-convert", "-f", "svg"], input=svg.encode(), capture_output=True, check=True)
    return re.sub(r"-?\d+\.\d{3,}", lambda m: f"{float(m.group()):.2f}".rstrip("0").rstrip("."), out.stdout.decode())


def png(svg, path, zoom=2):
    subprocess.run(["rsvg-convert", "-z", str(zoom), "-o", str(path)], input=svg.encode(), check=True)


# --------------------------------------------------------------------------------------------------
# 1. Title card: existing model against the proposed model (short report, Table 2)
# --------------------------------------------------------------------------------------------------

MAPE_OLD, MAPE_NEW = 171.2, 27.6
RMSE_OLD, RMSE_NEW = 99504, 10089
MAE_OLD, MAE_NEW = 51791, 8338


def drop(old, new):
    return f"{(old - new) / old * 100:.1f}% lower"


def hero_body(top=0, stats=True):
    y = lambda v: v + top
    b = [
        caps(PAD, y(68), "Senior design project  ·  Bilkent University  ×  Hayat Finans  ·  2025–2026",
             C["green_hi"], size=12),
        caps(W - PAD, y(68), "R  ·  tidymodels  ·  Shiny", anchor="end", size=12),
        t(PAD, y(136), "Customer income prediction", 62, 700, family=DISPLAY, track=-1.6),
        t(PAD, y(178), e("A model that estimates applicant income for a digital bank from credit bureau,"),
          19, 400, C["ink2"]),
        t(PAD, y(205), e("demographic and location data, in place of a rule tied to one government record."),
          19, 400, C["ink2"]),
        hline(y(240)),
        # existing model
        caps(PAD, y(276), "Existing model"),
        t(PAD, y(366), f"{MAPE_OLD}%", 76, 600, C["slate"], family=DISPLAY, track=-2),
        # arrow
        f'<path d="M338,{y(338)} h54 m-13,-11 l13,11 l-13,11" fill="none" stroke="{C["ink3"]}" '
        f'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>',
        # proposed model
        caps(430, y(276), "Proposed model  ·  LASSO", C["green_hi"]),
        t(424, y(366), f"{MAPE_NEW}%", 104, 700, C["green_hi"], family=DISPLAY, track=-3),
        # what the number is
        t(W - PAD, y(322), e(drop(MAPE_OLD, MAPE_NEW)), 22, 600, anchor="end", family=DISPLAY),
        t(W - PAD, y(346), "error against", 14, 400, C["ink2"], anchor="end"),
        t(W - PAD, y(365), "verified income", 14, 400, C["ink2"], anchor="end"),
        # the same two numbers as lengths
        bar(PAD, y(396), W - 2 * PAD, 8, C["slate"], 0.55),
        bar(PAD, y(412), (W - 2 * PAD) * MAPE_NEW / MAPE_OLD, 8, C["green"]),
        t(PAD, y(446), e("Mean absolute percentage error on the held-out test set. Lower is better."),
          13, 400, C["ink3"]),
    ]
    if not stats:
        return "\n".join(b)
    b.append(hline(y(470)))
    stats = [
        ("RMSE", f"{RMSE_OLD:,} → {RMSE_NEW:,} TL", drop(RMSE_OLD, RMSE_NEW)),
        ("MAE", f"{MAE_OLD:,} → {MAE_NEW:,} TL", drop(MAE_OLD, MAE_NEW)),
        ("Validation", "7 models, 10-fold cross-validation", "same folds, same held-out test set"),
    ]
    for (label, value, note), x in zip(stats, (PAD, 340, 632)):
        b.append(caps(x, y(500), label))
        b.append(t(x, y(525), e(value), 16, 500))
        b.append(t(x, y(546), e(note), 13, 500, C["green_hi"] if note.endswith("lower") else C["ink3"]))
    return "\n".join(b)


def hero():
    return card(574, hero_body())


def social_preview():
    """1280 x 640, full bleed (no rounded corners), the title card centred."""
    scale = 1280 / W
    h = 640 / scale
    inner = card(h, hero_body(top=(h - 502) / 2, stats=False), radius=0)   # the block spans y = 56 to 446
    return inner.replace(f'width="{W}" height="{h}"', 'width="1280" height="640"', 1)


# --------------------------------------------------------------------------------------------------
# 2. The seven models under the same 10-fold cross-validation (short report, Table 1)
# --------------------------------------------------------------------------------------------------

# (model, note, R squared, RMSE, MAE), log-income scale
MODELS = [
    ("LightGBM", "accuracy benchmark", 0.4973, 0.3118, 0.2486),
    ("XGBoost", "", 0.4760, 0.3200, 0.2610),
    ("Random forest", "", 0.4515, 0.3335, 0.2748),
    ("LASSO regression", "proposed model", 0.4241, 0.3336, 0.2757),
    ("OLS regression", "", 0.3977, 0.3421, 0.2786),
    ("Decision tree", "", 0.3694, 0.3642, 0.2882),
    ("k-NN", "", 0.1601, 0.4201, 0.3268),
]


def models():
    x_bar, bar_max, r2_max = 252, 400, 0.5
    x_rmse, x_mae = 804, W - PAD
    top, row = 150, 46
    b = [
        t(PAD, 62, "Seven models, one validation protocol", 26, 600, family=DISPLAY, track=-0.4),
        t(PAD, 90, e("10-fold cross-validation on log income. R² is the squared correlation between observed "
                     "and out-of-fold predicted values."), 14, 400, C["ink2"]),
        caps(PAD, top - 22, "Model"),
        caps(x_bar, top - 22, "R²  (higher is better)"),
        caps(x_rmse, top - 22, "RMSE", anchor="end"),
        caps(x_mae, top - 22, "MAE", anchor="end"),
        hline(top - 8),
    ]
    for i, (name, note, r2, rmse, mae) in enumerate(MODELS):
        y = top + i * row
        mid = y + row / 2
        marked = bool(note)
        b.append(t(PAD, mid + (-2 if marked else 5), e(name), 16, 600 if marked else 500))
        if marked:
            b.append(t(PAD, mid + 15, e(note), 12, 500, C["green_hi"]))
        w = bar_max * r2 / r2_max
        b.append(bar(x_bar, mid - 7, w, 14, C["green"], 1.0 if marked else 0.42))
        b.append(t(x_bar + w + 10, mid + 5, f"{r2:.4f}", 14, 600 if marked else 500,
                   C["ink"] if marked else C["ink2"]))
        b.append(t(x_rmse, mid + 5, f"{rmse:.4f}", 14, 500, C["ink2"], anchor="end"))
        b.append(t(x_mae, mid + 5, f"{mae:.4f}", 14, 500, C["ink2"], anchor="end"))
        if i < len(MODELS) - 1:
            b.append(f'<line x1="{PAD}" y1="{y + row}" x2="{W - PAD}" y2="{y + row}" stroke="{C["line"]}" '
                     f'stroke-width="1" stroke-opacity="0.55"/>')
    bottom = top + len(MODELS) * row
    b.append(f'<line x1="{x_bar}" y1="{top - 8}" x2="{x_bar}" y2="{bottom}" stroke="{C["ink3"]}" stroke-width="1"/>')
    b.append(hline(bottom))
    b.append(t(PAD, bottom + 30, e("RMSE and MAE in log units. Source: short report, Table 1."), 13, 400, C["ink3"]))
    return card(bottom + 54, "\n".join(b), glow=(0.95, 1.1, 0.6, 0.22))


# --------------------------------------------------------------------------------------------------
# 3. The pipeline in six steps
# --------------------------------------------------------------------------------------------------

STEPS = [
    ("Bank extract", "Application records:", "credit bureau, demographics", "and location. 123 fields."),
    ("Clean and remove leakage", "Sentinel codes become", "missing values; fields that", "reveal the target are removed."),
    ("Features and location", "Log income, age squared,", "limit ratios, average rent", "of the province."),
    ("Explainable track", "OLS diagnostics, LASSO", "selection, a reduced linear", "model with VIF at most 10."),
    ("Predictive track", "Tree, random forest, k-NN,", "XGBoost and LightGBM", "on the same folds."),
    ("Evaluate and deliver", "Held-out test in TL, error", "analysis, a decision-support", "app in R Shiny."),
]


def pipeline():
    cols, gap = 3, 24
    bw = (W - 2 * PAD - (cols - 1) * gap) / cols
    bh, top = 150, 112
    b = [
        t(PAD, 62, "From the bank's extract to a decision-support app", 26, 600, family=DISPLAY, track=-0.4),
        t(PAD, 90, e("Two modelling tracks share one split, one set of folds and one held-out test set."),
          14, 400, C["ink2"]),
    ]
    for i, (title, *lines) in enumerate(STEPS):
        col, r = i % cols, i // cols
        x, y = PAD + col * (bw + gap), top + r * (bh + gap)
        b.append(f'<rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="{bh}" rx="12" fill="{C["panel"]}" '
                 f'fill-opacity="0.72" stroke="{C["line"]}" stroke-width="1"/>')
        b.append(caps(x + 20, y + 30, f"{i + 1:02d}", C["green_hi"], size=12))
        b.append(t(x + 20, y + 59, e(title), 18, 600, family=DISPLAY))
        for k, line in enumerate(lines):
            b.append(t(x + 20, y + 86 + 20 * k, e(line), 14, 400, C["ink2"]))
        if col < cols - 1:   # chevron to the next step; a plus between the two tracks, which run side by side
            cx, cy = x + bw + gap / 2, y + bh / 2
            mark = f"M{cx - 6:.1f},{cy} h12 M{cx:.1f},{cy - 6} v12" if i == 3 else f"M{cx - 3.5:.1f},{cy - 6} l6,6 l-6,6"
            b.append(f'<path d="{mark}" fill="none" stroke="{C["ink3"]}" '
                     f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    return card(top + 2 * bh + gap + PAD, "\n".join(b), glow=(0.05, 1.15, 0.6, 0.20))


# --------------------------------------------------------------------------------------------------
# 4. Existing images on the same card (only with --frame)
# --------------------------------------------------------------------------------------------------

def data_uri(image):
    buf = io.BytesIO()
    image.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def plate(image, title, source, max_w=W - 2 * 24 - 2 * 20, max_h=500, bleed=False):
    """An existing image on the card, title and source underneath. Charts sit on white paper with a margin;
    with bleed=True the image fills the panel edge to edge (for screenshots)."""
    m, pad = 24, 0 if bleed else 20
    paper_w = W - 2 * m
    scale = paper_w / image.width if bleed else min(max_w / image.width, max_h / image.height, 1.0)
    iw, ih = image.width * scale, image.height * scale
    paper_h = ih + 2 * pad
    b = [
        f'<clipPath id="paper"><rect x="{m}" y="{m}" width="{paper_w}" height="{paper_h:.1f}" rx="12"/></clipPath>',
        f'<rect x="{m}" y="{m}" width="{paper_w}" height="{paper_h:.1f}" rx="12" fill="#ffffff"/>',
        f'<image clip-path="url(#paper)" x="{(W - iw) / 2:.1f}" y="{m + pad}" width="{iw:.1f}" height="{ih:.1f}" '
        f'preserveAspectRatio="none" xlink:href="{data_uri(image)}"/>',
        t(m + 4, m + paper_h + 30, e(title), 15, 600),
        t(W - m - 4, m + paper_h + 30, e(source), 13, 400, C["ink3"], anchor="end"),
    ]
    return card(m + paper_h + 52, "\n".join(b), glow=(0.9, 1.3, 0.5, 0.18))


def window(image, title):
    """A screenshot in a plain window frame on the card."""
    m, bar_h = 40, 38
    ww = W - 2 * m
    ih = ww * image.height / image.width
    b = [
        f'<clipPath id="win"><rect x="{m}" y="{m}" width="{ww}" height="{bar_h + ih:.1f}" rx="12"/></clipPath>',
        *[f'<rect x="{m - d / 2}" y="{m + d}" width="{ww + d}" height="{bar_h + ih:.1f}" rx="{12 + d / 2}" fill="#000000" '
          f'fill-opacity="0.09"/>' for d in (4, 9, 15, 22)],
        f'<g clip-path="url(#win)">',
        f'<rect x="{m}" y="{m}" width="{ww}" height="{bar_h}" fill="#1b2d4a"/>',
        *[f'<circle cx="{m + 22 + 18 * i}" cy="{m + bar_h / 2}" r="5" fill="#ffffff" fill-opacity="0.22"/>' for i in range(3)],
        t(W / 2, m + bar_h / 2 + 4.5, e(title), 13, 500, C["ink2"], anchor="middle"),
        f'<image x="{m}" y="{m + bar_h}" width="{ww}" height="{ih:.1f}" preserveAspectRatio="none" xlink:href="{data_uri(image)}"/>',
        '</g>',
        f'<rect x="{m + 0.5}" y="{m + 0.5}" width="{ww - 1}" height="{bar_h + ih - 1:.1f}" rx="11.5" fill="none" '
        f'stroke="#ffffff" stroke-opacity="0.14"/>',
    ]
    return card(2 * m + bar_h + ih + 8, "\n".join(b), glow=(0.5, 1.25, 0.7, 0.26))


# chart file in the source folder -> (title, source). The charts come from the team's reports.
PLATES = {
    "declared_vs_verified_income": ("Declared income against income verified through e-Devlet", "Detailed report"),
    "income_log_distribution": ("Verified income on a logarithmic scale", "Progress presentation"),
    "income_by_age_group": ("Mean income by age group", "Short report"),
    "age_income_by_education": ("Age and income profiles by education level", "Detailed report"),
    "lasso_tuning_curve": ("LASSO tuning: cross-validated RMSE against the penalty", "Detailed report"),
    "reduced_ols_coefficients": ("Coefficients of the reduced linear model", "Detailed report"),
    "partial_residual_plots": ("Partial residual plots of the linear model", "Detailed report"),
    "rent_by_income_quartile": ("Provincial average rent by income quartile", "Detailed report"),
    "interaction_tree": ("Interactions suggested by a regression tree", "Detailed report"),
    "calibration_by_decile": ("Mean predicted and observed income by prediction decile", "Detailed report"),
    "feature_importance_across_models": ("Relative feature importance across five models", "Progress presentation"),
    "inconsistency_diagnostics": ("The largest errors by card limit and verified income", "Detailed report"),
}

# thumbnail -> (document, page shown)
COVERS = {
    "cover_short_report": (REPORTS / "HYFGT_booklet_report.pdf", 1),
    "cover_detailed_report": (REPORTS / "HYFGT_first_progress_report.pdf", 2),   # page 1 carries only the team name
    "cover_presentation": (REPORTS / "HYFGT_second_progress_presentation.pdf", 1),
    "cover_poster": (ROOT / "docs" / "HYFGT_poster.pdf", 1),
}


def cover(pdf, page, w=480, h=372):
    """One page of a PDF as a thumbnail on the card. Tall pages run off the bottom edge, wide ones are shown whole."""
    from PIL import Image
    raw = subprocess.run(["pdftoppm", "-png", "-f", str(page), "-l", str(page), "-scale-to-x", "880", "-scale-to-y", "-1",
                          str(pdf)], capture_output=True, check=True).stdout
    img = Image.open(io.BytesIO(raw)).convert("RGB")
    m = 28
    iw = w - 2 * m
    ih = iw * img.height / img.width
    if ih > h - 2 * m:      # tall page: start below the top margin and let the card cut it off
        y, visible = m + 6, h - m - 6
        img = img.crop((0, 0, img.width, int(visible * img.width / iw) + 2))
        ih = iw * img.height / img.width
        rx = 6
    else:                   # wide page: whole, centred
        y, rx = (h - ih) / 2, 8
    b = [
        f'<clipPath id="tile"><rect width="{w}" height="{h}" rx="16"/></clipPath>',
        f'<clipPath id="page"><rect x="{m}" y="{y:.1f}" width="{iw}" height="{ih:.1f}" rx="{rx}"/></clipPath>',
        f'<g clip-path="url(#tile)">',
        *[f'<rect x="{m - d / 2}" y="{y + d:.1f}" width="{iw + d}" height="{ih:.1f}" rx="{rx + d / 2}" fill="#000000" '
          f'fill-opacity="0.10"/>' for d in (4, 10, 18)],
        f'<image clip-path="url(#page)" x="{m}" y="{y:.1f}" width="{iw}" height="{ih:.1f}" preserveAspectRatio="none" '
        f'xlink:href="{data_uri(img)}"/>',
        '</g>',
    ]
    return card(h, "\n".join(b), w=w, radius=16, glow=(0.5, 1.3, 0.8, 0.30))


def frame_all(src):
    """src holds the exported charts as <name>.png (names as in PLATES) and two captures of the running app:
    app.png (the prediction page as the window shows it) and app_result.png (the result area below the form)."""
    from PIL import Image
    for name, (title, source) in PLATES.items():
        f = src / f"{name}.png"
        if f.exists():
            png(plate(Image.open(f).convert("RGB"), title, source), OUT / f"{name}.png")
    if (src / "app.png").exists():
        png(window(Image.open(src / "app.png").convert("RGB"), "Income DSS"), OUT / "app.png")
    if (src / "app_result.png").exists():
        png(plate(Image.open(src / "app_result.png").convert("RGB"), "Prediction, context and the three models side by side",
                  "Demo mode, placeholder amounts", bleed=True), OUT / "app_result.png")
    for name, (pdf, page) in COVERS.items():
        png(cover(pdf, page), OUT / f"{name}.png")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--frame", type=Path, metavar="DIR", help="folder with the exported charts and app.png")
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    for stem, draw in (("hero", hero), ("models", models), ("pipeline", pipeline)):
        (OUT / f"{stem}.svg").write_text(outline(draw()), encoding="utf-8")
    png(social_preview(), ROOT / "docs" / "social-preview.png", zoom=1)
    if args.frame:
        frame_all(args.frame)
