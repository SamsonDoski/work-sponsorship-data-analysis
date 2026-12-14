# Codebook version 2, notes from the pilot

Pilot date: 11 November 2026
Sample: 12 postings from Built In Houston, dev-engineering section, entry-level
filter, page 1, taken in the order the page returned them.
Result: 11 coded, 1 excluded.

Distribution under codebook version 1:
  Code 2, explicitly excludes      2 of 11  (18%)
  Code 1, silent                   9 of 11  (82%)
  Code 0, explicitly offers        0 of 11  (0%)

---

## The headline finding

Eighty-two percent of postings say nothing at all about work authorization.
Not one of eleven explicitly offered sponsorship, including two postings that
are openly aimed at new graduates.

I verified NOV's posting against an independent aggregator to rule out the
possibility that Built In was truncating employer text. The silence is real.

This has three consequences for the design.

First, the three-level codebook is in practice a two-level codebook. If the
explicitly-offers row stays empty at scale, the condition I wrote for choosing
Cramer's V will fail, and I will collapse to binary and report Cohen's kappa.
The decision rule already handles this; the pilot tells me which branch it
takes.

Second, and more seriously: if most postings are silent, the posting may not be
where the filter lives. The knockout question sits inside the application form,
which the posting does not show. My screening measure may be measuring the
wrong surface. I do not have a fix for this yet and it is the most important
open question in the project.

Third, it makes the sensitivity check mandatory rather than optional. With
silence at 82 percent, the choice of which way to collapse the binary will move
the result substantially.

---

## Rules that broke

### R3, security clearance, needs rewriting (professor warned me about this prior)

Current rule: code per the other rules and set clearance = yes.

Two postings broke it.

Valiant Solutions requires a Department of War Secret clearance and says nothing
about sponsorship. Under R3 it codes as silent. But a Secret clearance requires
United States citizenship, so this posting excludes an F-1 student absolutely.
Coding it silent understates the exclusion.

Inca Digital requires a Tier 3 background investigation and states this is
"generally limited to U.S. citizens." I coded it 2, but the exclusion runs
through citizenship rather than through sponsorship, which is a different
mechanism from the one my research question names.

Proposed version 2 rule: a clearance or citizenship requirement that
functionally excludes non-citizens codes as 2, with a separate column recording
the mechanism, so that sponsorship-based and citizenship-based exclusions can be
separated or combined at analysis time. Report both ways.

### E-Verify is not covered by any rule

FiscalNote states it uses E-Verify. No rule in version 1 addresses this.
E-Verify confirms employment eligibility for people already hired; it is not a
sponsorship statement. Proposed version 2 rule: an E-Verify mention alone does
not trigger code 2 and is recorded in notes.

### Stale postings need a rule

HeroDevs was removed on 8 October 2026 but still appears in the Built In feed.
Proposed version 2 rule: a posting marked removed or closed is excluded from the
sample and logged, with the removal date recorded.

### The word "sponsor" is a trap for automated coding

Inca Digital's posting contains "We sponsor investigations for candidates
without one." That is background investigations, not visas. Any keyword search
on the word "sponsor" would code this posting wrong.

This matters directly for the scraper. Automated collection is fine, automated
coding on keywords is not. The scraper captures text; a human assigns the code.

---

## The frame problem

Built In's Houston feed is mostly national remote roles.

Of the 12, only alliantgroup and NOV are unambiguously Houston employers with
Houston-located work. Citadel's posting lists Houston among several cities but
reads as Miami-first. Kariba Systems is Palo Alto and New York. Augmodo is
headquartered in Seattle.

This breaks the match to the Hub extract, which is filtered to Houston-metro ZIP
codes. A national remote employer will have Hub rows, but in another state.

Two ways forward, and I have to pick one:

  A. Narrow the posting frame to Houston-located roles only, in-office and
     hybrid. Keeps the Houston Hub extract valid. Shrinks the available sample
     considerably.

  B. Keep the full Houston feed, including remote roles a Houston student can
     apply to, and re-pull the Hub data nationally rather than for Texas only.
     Larger files, but it matches what a student actually faces.

Option B is the better research. Option A is the cheaper one.

---

## What the pilot did not test

These captures are extractions of the work authorization language plus metadata,
not verbatim full posting text. The real collection must capture complete text so
that coding decisions can be re-checked later and so that a second coder has the
same material in front of them.
