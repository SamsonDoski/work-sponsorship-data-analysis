# Codebook v1 (DRAFT, not yet piloted)

**Unit of coding:** one entry-level software or IT posting. One posting per employer.

**Frame:** postings visible to a University of Houston student during the
2026 to 2027 recruiting cycle.

---

## Primary variable: SCREEN

How the posting treats work authorization and sponsorship.

| Code | Label | Applies when the posting |
| --- | --- | --- |
| 0 | Explicit offer | States sponsorship is available now or in future |
| 1 | Silent | Says nothing about sponsorship, visa status, or citizenship |
| 2 | Explicit exclusion | States sponsorship is unavailable, or requires authorization without sponsorship, or restricts to citizens or permanent residents |

### Code 0 examples
- "Visa sponsorship available"
- "We sponsor H-1B and welcome candidates who will require sponsorship"
- "Open to candidates requiring sponsorship now or in the future"

### Code 2 examples
- "Must be authorized to work in the US without sponsorship now or in the future"
- "We are unable to sponsor or take over sponsorship of an employment visa"
- "Applicants must be US citizens or permanent residents"

---

## Decision rules for the hard cases

These are the ones that will otherwise get coded inconsistently.

**R1. Authorization-only language.**
"Must be legally authorized to work in the United States" with NO mention of
sponsorship. Code **1 (Silent)** and set `auth_only = yes`.
Reason: an F-1 student on OPT IS legally authorized to work. This sentence does
not exclude them on its face. Flagging it lets you test later whether treating
it as exclusion changes the result.

**R2. Export control.**
"Must be a US person as defined by ITAR / EAR" or similar.
Code **2** and set `export_control = yes`.
Reason: the exclusion is real but the mechanism is legal compliance, not a
sponsorship preference. Keep it separable so a reader can remove it.

**R3. Security clearance.**
Posting requires an active or obtainable clearance.
Code per the other rules and set `clearance = yes`.
Reason: clearance usually requires citizenship, so it excludes by a third route.

**R4. Third-party recruiting language.**
"No C2C", "no third-party agencies", "no corp-to-corp".
This is about staffing vendors, not applicants. Does NOT trigger code 2.

**R5. Role scope.**
If the posting mentions sponsorship only in reference to other roles or other
offices, code on the role being advertised.

**R6. Multiple locations.**
Keep the posting if Houston is among the listed locations. Record all locations
in notes.

**R7. One posting per employer.**
If an employer has several qualifying postings, take the first one found and
note in `notes` how many others existed.

---

## Required for every coded posting

Record the **exact sentence** that drove the code, in the `quote` field.

This is not optional bookkeeping. It makes every code auditable, it lets a
second coder resolve disagreement by looking at the same words, and it gives
you quotable evidence in the writeup.

A code with no quote is a code you cannot defend.

---

## Reliability

Double-code a 20 percent subsample. Compute Cohen's kappa on SCREEN collapsed
to binary (2 versus not-2). Threshold 0.70. Below that, the rules are ambiguous:
revise the codebook and recode, do not proceed.

Note: kappa appears twice in this project. Here it measures whether the codebook
is applied consistently. In the analysis it measures whether screening and
sponsorship agree. Label them separately in writing.
