Olajide Olanipekun
Prof. Lawler
Data & Society in Practice
12 Nov. 2026

Screened Out Before the First Read: Work Authorization Filters and
International Students in the Entry-Level Technology Job Market

PROPOSAL DRAFT 3 - NEW MATERIAL (697 words)
Additions to the previous drafts, covering research design, methods, and
exploratory analysis.


Research Design

My sampling frame is job postings, not employers. This corrects a bias in my earlier plan. Building the frame from the USCIS H-1B Employer Data
Hub would have drawn my sample from the population of employers who already
sponsor, since an employer that has never filed a petition does not appear in
the Hub at all. Postings are what an international student actually encounters,
so they are the correct universe. I collect entry-level software and information
technology postings from Built In Houston, a public technology job board with a
city-specific feed and an entry-level filter, during the 2026 to 2027 recruiting
cycle. Postings are taken in the order the feed returns them rather than
selected. The employer list falls out of that collection, and the Hub becomes a
lookup table for employer behavior rather than my sampling frame. Limitation: employers who recruit only through their own
websites never enter the sample.


Methods

Each employer receives two codes. Screening comes from the posting language,
coded on three levels: explicitly excludes applicants requiring sponsorship,
silent on sponsorship, or explicitly offers it. Sponsorship behavior comes from
the Hub, coded on whether the employer has New Employment approvals in fiscal
years 2024 through 2026. Crossing the two produces a contingency table, and the
analysis is its off-diagonal, where the two measures disagree.

Where I need a two-by-two table I group Silent with Explicitly Offers, so the
split is between postings that explicitly shut the door and postings that do
not. This follows from the question, since the mechanism I am studying is a
knockout and a silent posting does not knock anyone out at the posting stage. I
report the opposite grouping as a sensitivity check. For a single summary I
report Cohen's kappa, which measures agreement between two classifications
after subtracting what chance would produce. If the
explicitly-offers row holds enough cases to keep expected cell counts at five or
above, I keep all three levels and report Cramer's V instead.


Exploratory Analysis: the petition side

Three analyses on 2,216 Houston-metro employers in NAICS codes 51 and 54, fiscal
years 2022 to 2026.

Univariate. Among the 1,059 employers with at least one New Employment approval
in fiscal years 2024 to 2026, the median is one and 53.5 percent filed exactly
one, while the largest filed 287. A binary sponsor variable therefore treats a
one-petition firm and a 287-petition firm identically, so I will report a graded
measure alongside it.

Bivariate. Comparing New Employment against Continuation approvals, the Pearson
correlation is 0.801 but the Spearman rank correlation is 0.041, meaning the
relationship is produced almost entirely by a handful of very large filers. The
cross-tabulation shows 342 employers, 19.9 percent, with Continuation approvals
and zero New Employment approvals. That group maintains an existing H-1B
workforce while hiring nobody new, and would have been invisible had I summed the six
petition categories.

Trend. The share of employers filing for a new hire is flat, 60.5 percent in
2022 to 59.0 percent in 2026, while the New Employment denial rate rose from 3.8
to 5.7 percent. Petition volumes move with federal immigration policy, so this
constrains claims about change over time rather than my within-cycle comparison.


Exploratory Analysis: the posting side

I piloted the codebook on twelve postings taken in feed order. Nine of the
eleven coded postings, 82 percent, said nothing at all about work authorization.
None explicitly offered sponsorship, including two roles aimed at new graduates.
I verified one posting against an independent aggregator to rule out truncation
by the job board.

Two consequences. The three-level coding is in practice two-level, so the
condition I set for Cramer's V will likely fail and I will collapse to binary.
More seriously, if most postings are silent, the posting may not be where the
filter operates. The sponsorship question sits inside the application form,
which the posting does not show, so my screening measure may be reading the
wrong surface. Resolving that is the central open problem in the project.

Four coding rules failed and are revised in codebook version 2. The clearance
rule is the clearest case: it classified a Secret-clearance role as silent even
though such a role excludes non-citizens absolutely.


Supporting Materials Submitted

analysis/hub_eda.py             the analysis script, runs end to end
analysis/eda_output.txt         every petition-side number above
analysis/fig1_distribution.png
analysis/fig2_quadrants.png
analysis/fig3_trend.png
codebook/codebook_v1.md         the piloted version
codebook/codebook_v2_notes.md   what broke and the proposed revisions
data/posting_log.csv            the twelve pilot postings, coded
postings/raw/                   the pilot captures
hub/Employer Information 2022-2026.csv   five raw USCIS extracts
