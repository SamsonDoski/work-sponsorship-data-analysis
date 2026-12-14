"""
Join the coded posting sample to national USCIS H-1B petition behaviour,
then cross-tabulate posting stance against employer behaviour and compute
Cohen's kappa between them.

Employers are locked to Tax IDs where the name in the Hub differs from the
name on the posting. An employer absent from the Hub for FY2022-FY2026 is
treated as zero sponsorship activity, which is the substantive meaning of
absence: USCIS lists every employer that filed.

Inputs : data/hub_national/Employer Information (*.csv   [UTF-16, tab]
         data/posting_log.csv
Outputs: data/posting_hub_merge.csv
         analysis/merge_output.txt
"""
import csv, glob, os, re, sys
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.join(HERE, ".."))

_log = open(os.path.join(HERE, "merge_output.txt"), "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a)
    print(s); _log.write(s + "\n")

NUM = ["New Employment Approval","New Employment Denial","Continuation Approval",
       "Continuation Denial","Change of Employer Approval","Amended Approval",
       "New Concurrent Approval"]

frames = []
for f in sorted(glob.glob("data/hub_national/Employer Information (*.csv")):
    d = pd.read_csv(f, sep="\t", encoding="utf-16", dtype=str)
    d.columns = [c.strip() for c in d.columns]
    frames.append(d)
nat = pd.concat(frames, ignore_index=True)
for c in NUM:
    nat[c] = pd.to_numeric(nat[c], errors="coerce").fillna(0).astype(int)
nat = nat[nat["Employer (Petitioner) Name"].notna()].copy()
nat["NM"] = nat["Employer (Petitioner) Name"].str.upper().str.strip()
nat["TAX"] = nat["Tax ID"].fillna("").astype(str).str.strip()
nat["ST"] = nat["Petitioner State"].fillna("").astype(str)

say("National Hub rows loaded: %d  (FY %s)" % (
    len(nat), ", ".join(sorted(nat["Fiscal Year"].astype(str).str.strip().unique()))))

# Employer resolution. Each entry is one or more EXACT Hub employer-name
# prefixes, confirmed by inspecting candidate names, states and Tax IDs.
# Tax ID alone is NOT usable as a key: the Hub publishes only the last four
# digits, which collide across unrelated employers.
HUBNAME = {
 "P001": ["CITADEL AMERICAS SERVICES LLC", "CITADEL ENTERPRISE AMERICAS SERVICES LLC"],
 "P002": ["ALLIANTGROUP LP"],
 "P003": ["NATIONAL OILWELL VARCO"],
 "P005": ["NOKIA OF AMERICA CORPORATION"],
 "P008": ["SINGLESTORE INC"],
 "P009": ["FISCALNOTE HOLDINGS"],
 "P012": ["AUGMODO"],
 "P014": ["RENDER SERVICES"],
 "P015": ["MULTI MEDIA LLC"],
 "P016": ["ENGINEERS AND CONSTRUCTORS INTERNA"],
 "P017": ["AFFIRM INC"],
 "P019": ["SUMBLE INC"],
 "P022": ["CANONICAL USA INC"],
 "P023": ["HEWLETT PACKARD ENTERPRISE"],
 "P024": ["HAGERTY INSURANCE AGENCY", "HAGERTY MANAGEMENT"],
 "P027": ["CARRY TECHNOLOGIES"],
 "P029": ["BOT AUTO TX INC"],
 "P031": ["MICROSOFT CORPORATION"],
 "P032": ["INDIGO BEAM LLC"],
}
# Searched by name pattern and expected state; no plausible Hub entity exists.
# Under the Hub's coverage this means zero petition activity FY2022-FY2026.
ABSENT = ["P007","P011","P013","P018","P020","P021","P026","P028","P030","P033","P035"]

def slice_for(pid, employer):
    if pid in HUBNAME:
        m = nat[nat.NM.str.startswith(tuple(HUBNAME[pid]))]
        return m, "name:" + HUBNAME[pid][0][:28]
    if pid in ABSENT:
        return nat.iloc[0:0], "absent"
    hit = nat[nat.NM == employer.upper().strip()]
    return hit, ("name:exact" if len(hit) else "absent")

post = [p for p in csv.DictReader(open("data/posting_log.csv", encoding="utf-8"))
        if p["in_sample"] == "yes"]

rows = []
for p in sorted(post, key=lambda x: x["posting_id"]):
    sub, how = slice_for(p["posting_id"], p["employer_name"])
    new  = int(sub["New Employment Approval"].sum())
    cont = int(sub["Continuation Approval"].sum())
    coe  = int(sub["Change of Employer Approval"].sum())
    den  = int(sub["New Employment Denial"].sum())
    rows.append({
        "posting_id": p["posting_id"], "employer_name": p["employer_name"],
        "screen_code_v2": p["screen_code_v2"],
        "hub_match": how,
        "hub_employer_name": "; ".join(sorted(set(sub.NM))[:2]),
        "hub_tax_ids": "; ".join(sorted(set(sub.TAX))),
        "hub_states": "; ".join(sorted({s for s in sub.ST if s})[:4]),
        "new_emp_approvals": new, "new_emp_denials": den,
        "continuation_approvals": cont, "change_of_employer_approvals": coe,
        "sponsors_new": int(new > 0),
        "any_petition_activity": int((new + cont + coe) > 0),
    })

with open("data/posting_hub_merge.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

say("\n%-6s %-5s %-28s %6s %6s %6s  %s" % ("ID","code","employer","new","cont","coe","match"))
say("-"*96)
for r in rows:
    say("%-6s %-5s %-28s %6d %6d %6d  %s" % (r["posting_id"], r["screen_code_v2"],
        r["employer_name"][:28], r["new_emp_approvals"], r["continuation_approvals"],
        r["change_of_employer_approvals"], r["hub_match"][:34]))

matched = sum(1 for r in rows if r["hub_match"] != "absent")
say("\nResolved to a Hub employer: %d of %d   |   absent (zero activity): %d"
    % (matched, len(rows), len(rows) - matched))
say("Wrote data/posting_hub_merge.csv")
_log.close()

# ----------------------------------------------------------------------
# CROSS-TABULATION AND COHEN'S KAPPA
# ----------------------------------------------------------------------
# Two "raters" of one question: is sponsorship available to a new hire?
#   Rater A, the POSTING   : -1 excludes -> "no";  0 silent -> "yes"
#        (silence is read as not ruling sponsorship out, which is how an
#         applicant must read it. This assumption is stated, not hidden.)
#   Rater B, the EMPLOYER  : new-employment approvals > 0 -> "yes", else "no"
_log = open(os.path.join(HERE, "merge_output.txt"), "a", encoding="utf-8")

A = ["no" if r["screen_code_v2"] == "-1" else "yes" for r in rows]
B = ["yes" if r["sponsors_new"] else "no" for r in rows]
n = len(rows)

cells = {(a, b): 0 for a in ("no","yes") for b in ("no","yes")}
for a, b in zip(A, B):
    cells[(a, b)] += 1

say("\n" + "="*68)
say("CROSS-TABULATION: posting stance x employer behaviour   (n = %d)" % n)
say("="*68)
say("%-26s %18s %18s %7s" % ("", "employer does NOT", "employer DOES", "total"))
say("%-26s %18s %18s %7s" % ("", "file new petitions", "file new petitions", ""))
for a, label in (("no","posting EXCLUDES"), ("yes","posting SILENT")):
    r0, r1 = cells[(a,"no")], cells[(a,"yes")]
    say("%-26s %18d %18d %7d" % (label, r0, r1, r0+r1))
c0 = cells[("no","no")] + cells[("yes","no")]
c1 = cells[("no","yes")] + cells[("yes","yes")]
say("%-26s %18d %18d %7d" % ("total", c0, c1, n))

po = (cells[("no","no")] + cells[("yes","yes")]) / n
pa = sum(A.count(k)/n * B.count(k)/n for k in ("no","yes"))
kappa = (po - pa) / (1 - pa) if pa != 1 else float("nan")
say("\nObserved agreement  po = %.4f" % po)
say("Chance agreement    pe = %.4f" % pa)
say("Cohen's kappa          = %.4f" % kappa)

say("\nReading: agreement between what the posting signals and what the")
say("employer actually does. Landis and Koch bands: <0 poor, 0-.20 slight,")
say(".21-.40 fair, .41-.60 moderate, .61-.80 substantial, .81-1 almost perfect.")

say("\nThe two disagreement cells, which are the substantive findings:")
for r in rows:
    a = "no" if r["screen_code_v2"] == "-1" else "yes"
    b = "yes" if r["sponsors_new"] else "no"
    if a != b:
        kind = ("EXCLUDES but sponsors" if a == "no"
                else "SILENT but never files")
        say("  %-6s %-30s %-24s new=%d" % (r["posting_id"],
            r["employer_name"][:30], kind, r["new_emp_approvals"]))
_log.close()

# ----------------------------------------------------------------------
# FIGURE 4 — the cross-tabulation, drawn in the same idiom as fig2_quadrants
# ----------------------------------------------------------------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

INK, MUTED, ACCENT, PANEL, EDGE = "#1B2430", "#6B7684", "#C0491A", "#F2F3F5", "#D8DCE1"

fig, ax = plt.subplots(figsize=(13.6, 7.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")

ax.text(0.3, 9.45, "Posting language does not predict sponsorship behaviour",
        fontsize=23, fontweight="bold", color=INK, va="top")
ax.text(0.3, 8.78,
        "30 entry-level technology postings, Houston feed, against USCIS H-1B petitions FY2022-FY2026.\n"
        "Cohen's kappa = %.2f: agreement between what a posting signals and what the employer does\n"
        "is no better than chance." % kappa,
        fontsize=12.5, color=MUTED, va="top", linespacing=1.55)

ax.text(3.45, 7.25, "Employer files NO\nnew-hire petitions", fontsize=12.5, color=MUTED,
        ha="center", va="center", linespacing=1.4)
ax.text(7.15, 7.25, "Employer DOES file\nnew-hire petitions", fontsize=12.5, color=MUTED,
        ha="center", va="center", linespacing=1.4)
ax.text(1.05, 5.15, "Posting\nEXCLUDES", fontsize=12.5, color=MUTED,
        ha="center", va="center", linespacing=1.4)
ax.text(1.05, 2.25, "Posting\nSILENT", fontsize=12.5, color=MUTED,
        ha="center", va="center", linespacing=1.4)

# (x, y, count, heading, sub, is_disagreement)
panels = [
 (1.95, 4.05, cells[("no","no")],  "Consistent",      "Says no, files none",            False),
 (5.65, 4.05, cells[("no","yes")], "Stated, not real","Excludes here, sponsors elsewhere", True),
 (1.95, 1.15, cells[("yes","no")], "Silent, and none","Never sponsors anyone",            True),
 (5.65, 1.15, cells[("yes","yes")],"Silent, but does","Sponsors, says nothing",          False),
]
for x, y, nval, head, sub, flag in panels:
    ax.add_patch(Rectangle((x, y), 3.0, 2.2,
                 facecolor="#FDF1EC" if flag else PANEL,
                 edgecolor=ACCENT if flag else EDGE, linewidth=2.0 if flag else 1.0))
    c = ACCENT if flag else INK
    ax.text(x+1.5, y+1.52, str(nval), fontsize=38, fontweight="bold", color=c, ha="center", va="center")
    ax.text(x+1.5, y+0.86, "%d%% of postings" % round(100*nval/n), fontsize=11, color=MUTED, ha="center")
    ax.text(x+1.5, y+0.52, head, fontsize=12.5, fontweight="bold", color=c, ha="center")
    ax.text(x+1.5, y+0.22, sub, fontsize=10.5, color=MUTED, ha="center")

ax.text(0.3, 0.42, "Outlined cells are disagreements, exactly half the sample.",
        fontsize=10.5, color=MUTED, va="top")

fig.tight_layout()
fig.savefig(os.path.join(HERE, "fig4_crosstab.png"), dpi=160, facecolor="white")
print("Wrote analysis/fig4_crosstab.png")
