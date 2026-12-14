# Codebook version 2

Supersedes version 1 for all coding from 17 November 2026 onward.
Version 1 is kept unchanged as the record of what the pilot actually tested.
See codebook_v2_notes.md for what the pilot broke and why.

**Unit of coding:** one entry-level software or information technology posting.
One posting per employer.

**Frame:** entry-level software and information technology postings on Built In
Houston, taken in the order the feed returns them, during the 2026 to 2027
recruiting cycle.

---

## What changed from version 1

1. The screening scale is renumbered to -1, 0, +1. Version 1 used 2, 1, 0.
2. Rule R3 is reversed: a security clearance requirement now codes as exclusion.
3. New rules R5, R6, R7 for E-Verify, the word "sponsor" used non-immigration,
   and postings removed from the feed.
4. New column exclusion_mechanism, so exclusions through sponsorship,
   citizenship and clearance can be separated or combined at analysis time.
5. New column in_sample. Version 1 used screen_code = -1 to mark a dropped
   posting, which now collides with the exclusion code.

---

## Table 1. Variables recorded for every posting

| Variable | Type | Allowed values | Source |
| --- | --- | --- | --- |
| posting_id | identifier | P001, P002, ... | assigned at collection |
| employer_name | text | as printed | posting |
| posting_title | text | as printed | posting |
| source | text | the feed or site | collection |
| url | text | full link | posting |
| capture_date | date | YYYY-MM-DD | collection |
| raw_file | text | file name in postings/raw/ | collection |
| in_sample | binary | yes, no | rule R7 |
| screen_code_v1 | ordinal | 2, 1, 0 | historical, pilot only |
| screen_code_v2 | ordinal | -1, 0, +1 | coder judgment |
| exclusion_mechanism | nominal | sponsorship, citizenship, clearance, none | coder judgment |
| auth_only | binary | yes, no | rule R1 |
| everify | binary | yes, no | rule R5 |
| quote | text | the exact sentence, verbatim, or blank | posting |
| coder | text | initials | collection |
| notes | text | free | coder |

---

## Table 2. The screening variable

| Code | Label | Apply when the posting | Do NOT apply when | Pilot example |
| --- | --- | --- | --- | --- |
| -1 | Excludes | States sponsorship is unavailable, requires authorization without sponsorship now or in future, restricts to citizens or permanent residents, or requires a security clearance | The only restriction is E-Verify, or "sponsor" refers to something other than immigration | Nokia: "Due to NSA Requirements for this role, sponsorship will not be offered. Qualified candidates must be US Citizen or Greencard holder" |
| 0 | Silent | Makes no statement about sponsorship, visa status, citizenship or clearance anywhere in the text | Any rule in Table 3 applies | NOV, Associate Software Engineer Pathway: no such sentence anywhere |
| +1 | Offers | States sponsorship is available now or in the future | Sponsorship is mentioned only for other roles or offices | None found in the twelve-posting pilot |

**Why the scale is signed.** Zero means neutral, so the sign carries direction
and the mean of the column is interpretable: a mean of -0.27 reads as "the
average posting leans exclusionary."

**The assumption this embeds.** A symmetric scale claims the step from silent to
excluding is the same size as the step from silent to offering. The pilot
puts that in question: if the knockout sits inside the application form and most
postings are silent, then silence may be quietly exclusionary and the true zero
sits left of where this scale places it. The sensitivity check below is a direct
test of that, so the assumption is declared rather than hidden.

---

## Table 3. Decision rules

| Rule | Situation | Code | Flags set | Reason |
| --- | --- | --- | --- | --- |
| R1 | "Must be legally authorized to work in the United States", no mention of sponsorship | 0 | auth_only = yes | An F-1 student on Optional Practical Training is legally authorized, so the sentence does not exclude them on its face. Flagged so the sensitivity check can test coding it as -1. |
| R2 | Export control, ITAR or EAR "US person" requirement | -1 | exclusion_mechanism = citizenship | Real exclusion, but the mechanism is legal compliance rather than sponsorship preference. |
| R3 | Security clearance required, whether or not citizenship is mentioned | -1 | exclusion_mechanism = clearance | REVISED. A clearance requires citizenship, so it excludes non-citizens absolutely. Version 1 coded this silent and understated exclusion. |
| R4 | "No corp-to-corp", "no third-party agencies" | per other rules | none | Refers to staffing vendors, not applicants. |
| R5 | E-Verify mentioned, nothing else | 0 | everify = yes | NEW. E-Verify confirms eligibility for people already hired. Not a sponsorship statement. |
| R6 | The word "sponsor" appears but refers to something other than immigration | per other rules | none | NEW. Inca Digital: "We sponsor investigations for candidates without one" means background investigations. |
| R7 | Posting marked removed or closed | not assigned | in_sample = no | NEW. HeroDevs was removed 8 October 2026 and still appeared in the feed. |
| R8 | Sponsorship mentioned only for other roles or offices | per the advertised role | none | Code the job being advertised. |
| R9 | Employer has several qualifying postings | code the first found | note the count | Keeps the unit at employer level. |

---

## The quote requirement

Every coded posting records the exact sentence that produced the code, verbatim,
in the quote column. Not a paraphrase.

It does three jobs. Two coders who disagree compare the same words rather than
their memories. When intercoder reliability comes out low, the quotes identify
which rule is ambiguous. And the quotes are the evidence in the writeup.

A code with no quote behind it cannot be defended. Rules R1 through R3 all exist
because a pilot posting's quote and its code disagreed with each other.

---

## Analysis

Primary binary collapse: group Silent with Offers, so the split is between
postings that explicitly shut the door and postings that do not. This follows
from the research question, since the mechanism is a knockout and a silent
posting does not knock anyone out at the posting stage.

Sensitivity check: group Silent with Excludes instead, and report both. This
tests whether zero belongs at zero.

Reliability: double-code a twenty percent subsample and compute Cohen's kappa on
the collapsed binary. Threshold 0.70. Below that, revise and recode rather than
proceeding.

---

## Pilot result under this version

Eleven postings in sample, one dropped under R7.

| Code | Count | Share |
| --- | --- | --- |
| -1 Excludes | 3 | 27% |
| 0 Silent | 8 | 73% |
| +1 Offers | 0 | 0% |

Mean -0.27.

Under version 1 the counts were 2 excluding and 9 silent, 82 percent silent.
The difference is rule R3: Valiant Solutions requires a Secret clearance and
says nothing about sponsorship, so version 1 read it as silent and version 2
reads it as exclusion.
