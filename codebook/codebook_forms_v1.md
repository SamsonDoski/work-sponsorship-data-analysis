# Application form codebook, version 1

A separate instrument from codebook_v2.md, not an extension of it.

**Why separate.** The posting codebook measures stance: a posting says something
about sponsorship, and the -1 / 0 / +1 scale records which way it leans. A form
has no stance. It asks a question and acts on the answer. Forcing a stance scale
onto a transactional field would measure nothing. So the form instrument records
presence and mechanism instead.

**Why it exists at all.** The pilot found 73 percent of postings silent on work
authorization and none offering sponsorship. If the knockout question lives in
the application form rather than the advertisement, then the posting measure is
reading the wrong surface, and that is the central open problem in the project.
This instrument is how that gets settled.

**Unit of coding:** one application form, linked to a posting by posting_id.

---

## Procedure

1. Open the posting's Apply link.
2. Advance through the form as far as it allows without submitting.
3. Record what the form asks.
4. Stop. Do not submit. Do not create an account that did not already exist.
5. Capture the sponsorship question verbatim, as a screenshot or copied text.

Nothing here involves giving false information, because nothing is submitted.
If a form cannot be seen without an account, that is recorded as unreachable
rather than worked around.

---

## Table 1. Variables

| Variable | Type | Values | Why it is recorded |
| --- | --- | --- | --- |
| posting_id | identifier | P001 ... | Links the form to its posting so the two can be crossed |
| form_url | text | the Apply destination | The form often sits on a different domain than the posting |
| form_platform | nominal | Greenhouse, Lever, Workday, iCIMS, Ashby, Taleo, own site, other | Tells whether the question is an employer choice or a vendor default |
| checked_date | date | YYYY-MM-DD | Forms change; the reading is dated |
| form_reachable | nominal | yes, account_required, dead_link, other | Separates "no question" from "could not look" |
| form_asks_sponsorship | binary | yes, no | The primary variable |
| form_sponsorship_wording | text | verbatim | Makes the code auditable, same rule as the posting codebook |
| sponsorship_question_type | nominal | generic, justified, conditional | Distinguishes boilerplate from a role-specific reason. See Table 3 |
| combined_code | derived | -1, 0, +1 | Resolves the posting code and the form together. See "The combined code" |
| form_asks_authorization | binary | yes, no | The second half of the two-question pattern |
| form_authorization_wording | text | verbatim | |
| form_blocks | nominal | yes, no, unobserved | Whether answering "requires sponsorship" visibly stops progression |
| form_stage | integer | page number where the question appeared | A question on page 4 filters differently than one on page 1 |
| form_other_screens | text | clearance, export control, none | Other exclusions that operate at form stage |
| notes | text | free | |

---

## Table 2. Decision rules

| Rule | Situation | What to record | Why |
| --- | --- | --- | --- |
| F1 | Form requires an account before anything is visible | form_reachable = account_required, stop | Creating accounts to observe is a different kind of research and needs its own justification |
| F2 | Form asks both "are you authorized to work" and "will you require sponsorship" | Record both wordings separately | This is the pattern that catches F-1 students on Optional Practical Training, who answer yes to the first and yes to the second |
| F3 | Form asks only "are you authorized to work in the United States" | form_asks_sponsorship = no, record the wording | An F-1 student on Optional Practical Training is authorized, so this question alone does not exclude. Mirrors rule R1 in codebook_v2.md |
| F4 | Cannot tell whether an answer blocks progression | form_blocks = unobserved | Do not infer a knockout from the presence of a question. Most forms do not reveal their logic |
| F5 | Sponsorship question appears several pages in | Record form_stage | A question buried at page 4 is a different applicant experience than one at page 1 |
| F6 | Apply link dead or posting removed | form_reachable = dead_link | Postings expire; this is the same problem rule R7 handles on the posting side |
| F7 | Form is a third-party redirect to a staffing agency | Record the platform and note it | The screening may belong to the agency rather than the employer, which changes who is doing the excluding |

---

## Table 3. Sponsorship question type

Applies only where form_asks_sponsorship = yes.

| Value | The form | Example |
| --- | --- | --- |
| generic | Asks the standard knockout with no reason given | "Will you now or in the future require sponsorship for employment visa status?" |
| justified | Asks and states why sponsorship is unavailable | "This role supports a federal contract and requires US citizenship, so we cannot sponsor" |
| conditional | Asks and states that sponsorship is possible under conditions | "We sponsor for certain roles; a recruiter will discuss eligibility" |

**Why this is recorded and not scored.** A generic question is boilerplate the
employer may never act on. A justified one names a reason that will not change,
so it is usually the more definite exclusion. Which is which cannot be inferred
from the presence of a question alone, so the type is recorded and the pattern
is read across the sample rather than decided case by case.

---

## The combined code

The posting code and the form are resolved into one value per employer.

- Either surface explicitly excludes: **-1**
- Otherwise either surface explicitly offers: **+1**
- Otherwise: **0**

**A form that merely asks does not change the code.** Asking is not excluding,
and treating it as exclusion would infer a decision from a question. Where the
form asks, that is already recorded in form_asks_sponsorship and its type.

| Posting code | Form asks about sponsorship | Form does not ask |
| --- | --- | --- |
| **Excludes (-1)** | -1. Exclusion stated twice. | -1. Stated but not operationalised. |
| **Silent (0)** | **0**, flagged. The posting says nothing and a question sits in the form. | 0. Silence means silence. |
| **Offers (+1)** | +1. Offers sponsorship and still asks. | +1. Consistent. |

## The finding this produces

Not a score. A count.

**Of the postings coded 0, how many carry a sponsorship question in the form?**

If most of them do ask, then a silent posting is not neutral. It is just holding
the question back until the application stage. That would mean two things. The
posting is the wrong place to be looking for the filter, and I should stop
grouping silent postings together with the ones that openly offer sponsorship.

If most of them do not ask, then silence really is silence. Those employers are
not screening on sponsorship at either stage, and grouping silent with offers is
the right call after all.

Reported as a count with its denominator, the claim stays an observation. Scored
as -1, it would be a guess about what the employer does with the answer.

That is a direct test of the merge decision, using observation rather than
inference from an almost empty cell.

---

## Limits already known

The form shows the question, not the decision. A form can ask about sponsorship
and never act on the answer, and a form can omit the question while the employer
screens on it later. This instrument measures where the question is asked, which
is one step closer to the filter than the posting, and still not the filter
itself.
