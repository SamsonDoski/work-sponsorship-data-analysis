"""
hub_eda.py  —  Exploratory analysis of the USCIS H-1B Employer Data Hub
Project: Screened Out Before the First Read (HON 4350)
Author:  Olajide Olanipekun

WHAT THIS DOES
  Reads the five raw Hub extracts in ../hub/, filters to Houston-metro
  technology employers, and produces the three exploratory analyses
  described in the workplan, plus the figures used in the slides.

INPUT   ../hub/Employer Information 20XX.csv   (FY2022-FY2026, State = TX)
        Note: despite the .csv extension these files are UTF-16, TAB separated.

OUTPUT  eda_output.txt        every number printed below
        fig1_distribution.png
        fig2_quadrants.png
        fig2b_scatter.png
        fig3_trend.png

RUN     python3 hub_eda.py        (needs pandas, numpy, matplotlib)
"""

import os, glob, sys
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
HUB  = os.path.join(HERE, "..", "data", "hub")
OUT  = HERE

# Echo everything to console and to eda_output.txt
_log = open(os.path.join(OUT, "eda_output.txt"), "w", encoding="utf-8")
def say(*a):
    line = " ".join(str(x) for x in a)
    print(line); _log.write(line + "\n")

# ----------------------------------------------------------------------
# 1. LOAD
# ----------------------------------------------------------------------
frames = []
for f in sorted(glob.glob(os.path.join(HUB, "Employer Information *.csv"))):
    d = pd.read_csv(f, sep="\t", encoding="utf-16", dtype=str)
    d.columns = [c.strip() for c in d.columns]
    frames.append(d)
if not frames:
    sys.exit("No Hub files found in %s" % HUB)
df = pd.concat(frames, ignore_index=True)

COUNTS = [c for c in df.columns if c.endswith("Approval") or c.endswith("Denial")]
for c in COUNTS:
    df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(int)
df["FY"]     = df["Fiscal Year"].astype(int)
df["zip3"]   = df["Petitioner Zip Code"].astype(str).str.strip().str[:3]
df["naics2"] = df["Industry (NAICS) Code"].astype(str).str.split(" - ").str[0]

say("=" * 68)
say("SCOPE AND FILTERING")
say("=" * 68)
say("Texas rows, FY2022-FY2026:", len(df))
say("Blank employer names:", int(df["Employer (Petitioner) Name"].isna().sum()),
    "| blank tax IDs:", int(df["Tax ID"].isna().sum()),
    "  (the USCIS data-quality caveat, observed)")

# Houston metro = ZIP prefixes 770-775. Chosen over City == 'HOUSTON' because
# the city field omits Katy, Sugar Land, Spring and The Woodlands.
HOU = {"770", "771", "772", "773", "774", "775"}
hou = df[df.zip3.isin(HOU)].copy()
say("\nHouston-metro rows (ZIP prefix 770-775):", len(hou))
say("Rows if filtering on City == HOUSTON instead:",
    int((hou["Petitioner City"].str.upper() == "HOUSTON").sum()),
    "-> %d rows (%.0f%%) would have been lost"
    % (len(hou) - (hou["Petitioner City"].str.upper() == "HOUSTON").sum(),
       100 * (1 - (hou["Petitioner City"].str.upper() == "HOUSTON").mean())))
say("\nTop cities captured:")
say(hou["Petitioner City"].value_counts().head(12).to_string())

# NAICS 51 (Information) and 54 (Professional, Scientific, Technical Services).
# 54 is broad and includes law and accounting firms: a known limitation.
tech = hou[hou.naics2.isin(["51", "54"])].copy()
tech = tech[tech["Employer (Petitioner) Name"].notna()].copy()
tech["key"] = (tech["Employer (Petitioner) Name"].str.strip().str.upper()
               + "||" + tech["Tax ID"].fillna("NA").str.strip())
say("\nHouston-metro rows in NAICS 51 or 54:", len(tech))
say("Distinct employers (name + tax ID), all years:", tech.key.nunique())
say("Employer-fiscal-year combinations spread across >1 row (multi-address):",
    int((tech.groupby(["key", "FY"]).size() > 1).sum()))

# Derived dataset 1: the filtered rows the analysis is built on.
DERIVED = os.path.join(HERE, "..", "data", "hub")
tech.drop(columns=["key"]).to_csv(
    os.path.join(DERIVED, "derived_houston_tech_rows.csv"), index=False)
say("\nWrote derived_houston_tech_rows.csv (%d rows) to data/hub/" % len(tech))

# ----------------------------------------------------------------------
# 2. EDA 1 — UNIVARIATE: distribution of New Employment approvals
# ----------------------------------------------------------------------
say("\n" + "=" * 68)
say("EDA 1 — UNIVARIATE: New Employment approvals per employer, FY2024-FY2026")
say("=" * 68)

recent = tech[tech.FY.isin([2024, 2025, 2026])]
emp = recent.groupby("key").agg(
    new_emp=("New Employment Approval", "sum"),
    new_den=("New Employment Denial", "sum"),
    cont=("Continuation Approval", "sum"),
    coe=("Change of Employer Approval", "sum"),
    amend=("Amended Approval", "sum"),
).reset_index()

# Derived dataset 2: one row per employer. This is what the quadrant chart,
# the distribution and both regression models are fit on.
_out = emp.copy()
_out["employer_name"] = _out["key"].str.split("||", regex=False).str[0]
_out["tax_id_last4"] = _out["key"].str.split("||", regex=False).str[1]
_out = _out[["employer_name", "tax_id_last4", "new_emp", "new_den",
             "cont", "coe", "amend"]]
_out.to_csv(os.path.join(HERE, "..", "data", "hub", "derived_houston_tech_employers.csv"),
            index=False)
say("Wrote derived_houston_tech_employers.csv (%d employers) to data/hub/\n" % len(_out))

s = emp.new_emp
say("Employers with any FY2024-FY2026 petition activity:", len(emp))
say("  with >=1 New Employment approval: %d (%.1f%%)" % ((s > 0).sum(), 100 * (s > 0).mean()))
say("  with zero New Employment approvals: %d (%.1f%%)" % ((s == 0).sum(), 100 * (s == 0).mean()))
say("NOTE: this denominator is employers that filed SOMETHING. Employers that")
say("      never filed do not appear in the Hub at all.")

pos = s[s > 0]
say("\nAmong the %d sponsors:" % len(pos))
say("  median %.0f   mean %.2f   max %d   total approvals %d"
    % (pos.median(), pos.mean(), pos.max(), pos.sum()))
for k in [1, 2, 3, 4, 5]:
    say("  exactly %d: %4d (%.1f%% of sponsors)" % (k, (pos == k).sum(), 100 * (pos == k).mean()))
say("  6 to 9:   %4d (%.1f%%)" % (((pos >= 6) & (pos <= 9)).sum(), 100 * ((pos >= 6) & (pos <= 9)).mean()))
say("  10+:      %4d (%.1f%%)" % ((pos >= 10).sum(), 100 * (pos >= 10).mean()))
top10 = pos.sort_values(ascending=False).head(10)
say("  top 10 employers hold %d of %d approvals (%.1f%%)"
    % (top10.sum(), pos.sum(), 100 * top10.sum() / pos.sum()))

# ----------------------------------------------------------------------
# 3. EDA 2 — BIVARIATE: New Employment vs Continuation
# ----------------------------------------------------------------------
say("\n" + "=" * 68)
say("EDA 2 — BIVARIATE: New Employment vs Continuation")
say("=" * 68)

a, b = emp.new_emp, emp.cont
n = len(emp)
# Spearman computed as Pearson on ranks (avoids a scipy dependency)
say("Pearson r  = %.3f   (driven by a few very large filers)" % a.corr(b))
say("Spearman r = %.3f   (rank correlation: essentially none)" % a.rank().corr(b.rank()))

both    = int(((a > 0) & (b > 0)).sum())
conly   = int(((a == 0) & (b > 0)).sum())
nonly   = int(((a > 0) & (b == 0)).sum())
neither = int(((a == 0) & (b == 0)).sum())
say("\nQuadrants:")
say("  new only        %4d (%.1f%%)  brings people in, nothing to maintain yet" % (nonly, 100 * nonly / n))
say("  both            %4d (%.1f%%)  hires new and retains" % (both, 100 * both / n))
say("  continuation    %4d (%.1f%%)  MAINTAINS A WORKFORCE, HIRES NOBODY NEW" % (conly, 100 * conly / n))
say("  neither         %4d (%.1f%%)  activity only in other petition categories" % (neither, 100 * neither / n))
say("\nThis is the empirical defense of coding on New Employment alone:")
say("summing the six petition columns would merge the 'retains only' group")
say("into the sponsor group, which is the error the research question turns on.")

# ----------------------------------------------------------------------
# 4. EDA 3 — TREND: FY2022 to FY2026
# ----------------------------------------------------------------------
say("\n" + "=" * 68)
say("EDA 3 — TREND: Houston-metro tech employers, FY2022-FY2026")
say("=" * 68)

rows = []
for fy in sorted(tech.FY.unique()):
    sub = tech[tech.FY == fy]
    e = sub.groupby("key")["New Employment Approval"].sum()
    rows.append({
        "FY": fy,
        "employers_with_rows": sub.key.nunique(),
        "employers_sponsoring": int((e > 0).sum()),
        "pct_sponsoring": round(100 * (e > 0).mean(), 1),
        "new_emp_approvals": int(sub["New Employment Approval"].sum()),
        "new_emp_denials": int(sub["New Employment Denial"].sum()),
        "continuation_approvals": int(sub["Continuation Approval"].sum()),
    })
tr = pd.DataFrame(rows)
tr["denial_rate_pct"] = (100 * tr.new_emp_denials
                         / (tr.new_emp_approvals + tr.new_emp_denials)).round(1)
say(tr.to_string(index=False))
say("\nCAVEAT: petition volumes move with federal immigration policy, so this")
say("series reflects the policy environment as well as employer intent. It")
say("constrains over-time claims, not the within-cycle comparison.")

# ----------------------------------------------------------------------
# 5. FIGURES
# ----------------------------------------------------------------------
INK, ACC, HI, MUT = "#1a1d23", "#0f7b8a", "#b4451f", "#9aa0a8"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": INK,
                     "ytick.color": INK, "axes.edgecolor": "#cfd4da"})

# --- fig 1: distribution among sponsors
vals = [int((pos == k).sum()) for k in [1, 2, 3, 4, 5]]
vals += [int(((pos >= 6) & (pos <= 9)).sum()), int((pos >= 10).sum())]
labs = ["1", "2", "3", "4", "5", "6-9", "10+"]
fig, ax = plt.subplots(figsize=(9, 4.6))
bars = ax.bar(labs, vals, color=[ACC] + [MUT] * 6, width=.72)
for r, v in zip(bars, vals):
    ax.text(r.get_x() + r.get_width() / 2, v + 8, str(v), ha="center", fontsize=11, color=INK)
ax.set_title("Over half of Houston tech sponsors filed exactly one new-hire petition",
             fontsize=14, loc="left", pad=14)
ax.set_xlabel("New Employment approvals, FY2024 to FY2026")
ax.set_ylabel("Employers")
ax.spines[["top", "right"]].set_visible(False)
ax.set_ylim(0, max(vals) * 1.16)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig1_distribution.png"), dpi=170); plt.close(fig)

# --- fig 2: quadrant matrix (the lead exhibit)
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.set_xlim(0, 2); ax.set_ylim(0, 2); ax.axis("off")
cells = [
    (0, 1, nonly,   "New hires only",       "Brings people in,\nnothing to maintain yet", False),
    (1, 1, both,    "Hires new and retains", "Does both",                                 False),
    (0, 0, neither, "Neither",              "Activity only in\nother petition categories", False),
    (1, 0, conly,   "Retains only",         "Maintains a workforce,\nhires nobody new",   True),
]
for cx, cy, v, title, sub_, hl in cells:
    ax.add_patch(Rectangle((cx + .03, cy + .03), .94, .94,
                           facecolor="#fdf1ec" if hl else "#f5f6f7",
                           edgecolor=HI if hl else "#d9dde1", lw=2.2 if hl else 1.2))
    col = HI if hl else INK
    ax.text(cx + .5, cy + .70, f"{v:,}", ha="center", fontsize=34, color=col, weight="bold")
    ax.text(cx + .5, cy + .56, f"{100*v/n:.0f}% of employers", ha="center", fontsize=11, color=MUT)
    ax.text(cx + .5, cy + .41, title, ha="center", fontsize=14, color=col, weight="bold")
    ax.text(cx + .5, cy + .24, sub_, ha="center", fontsize=10.5, color=INK, linespacing=1.45)
ax.text(.5, 2.07, "No Continuation approvals", ha="center", fontsize=12, color=MUT)
ax.text(1.5, 2.07, "Has Continuation approvals", ha="center", fontsize=12, color=MUT)
ax.text(-.05, 1.5, "Has New\nEmployment", ha="right", va="center", fontsize=12, color=MUT, linespacing=1.4)
ax.text(-.05, 0.5, "No New\nEmployment", ha="right", va="center", fontsize=12, color=MUT, linespacing=1.4)
fig.tight_layout(rect=[.085, .01, 1, .80])
fig.text(.055, .955, "Retention and recruitment are different populations",
         fontsize=17, ha="left", va="top", weight="bold")
fig.text(.055, .875,
         "%s Houston-metro tech employers, FY2024 to FY2026. Pearson r = %.2f but Spearman r = %.2f:\n"
         "the correlation comes from a few very large filers, not from how employers generally behave."
         % (f"{n:,}", a.corr(b), a.rank().corr(b.rank())),
         fontsize=10.5, color=MUT, linespacing=1.5, ha="left", va="top")
fig.savefig(os.path.join(OUT, "fig2_quadrants.png"), dpi=170); plt.close(fig)

# --- fig 2b: scatter, kept as backup evidence
fig, ax = plt.subplots(figsize=(8, 5.4))
ax.scatter(a + 0.5, b + 0.5, s=15, alpha=.3, color=ACC, edgecolors="none")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("New Employment approvals  (zero plotted at 0.5)")
ax.set_ylabel("Continuation approvals  (zero plotted at 0.5)")
ax.set_title("Only the handful of large filers sit on a diagonal", fontsize=14, loc="left", pad=30)
fig.text(.125, .875,
         "Everything below 10 petitions is a cloud, which is why Spearman r = 0.04 while Pearson r = 0.80.",
         fontsize=10, color=MUT, ha="left")
ax.annotate("a few very large filers\npull the Pearson correlation up",
            xy=(180, 400), xytext=(14, 320), fontsize=10, color=HI,
            arrowprops=dict(arrowstyle="->", color=HI, lw=1.3))
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig2b_scatter.png"), dpi=170); plt.close(fig)

# --- fig 3: trend
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.3))
a1.plot(tr.FY, tr.pct_sponsoring, marker="o", color=ACC, lw=2.2)
a1.set_ylim(0, 80); a1.set_title("Share of employers filing for a new hire", fontsize=12, loc="left")
a1.set_ylabel("Percent"); a1.set_xticks(tr.FY)
a2.plot(tr.FY, tr.denial_rate_pct, marker="o", color=HI, lw=2.2)
a2.set_ylim(0, 8); a2.set_title("New Employment denial rate", fontsize=12, loc="left")
a2.set_ylabel("Percent"); a2.set_xticks(tr.FY)
for axx in (a1, a2):
    axx.spines[["top", "right"]].set_visible(False); axx.set_xlabel("Fiscal year")
fig.suptitle("Houston-metro tech employers, FY2022 to FY2026", fontsize=13.5, x=.01, ha="left")
fig.tight_layout(rect=[0, 0, 1, .93]); fig.savefig(os.path.join(OUT, "fig3_trend.png"), dpi=170); plt.close(fig)

say("\nFigures written to %s" % OUT)
_log.close()
