---
written-by: ai
date: 2026-12-21
scope: every exact number, the simulated powers, the two propositions and the novelty claim
---

# Independent check of the numbers

An AI agent that did not write the draft re-derived its numbers with its own code, reran the shipped scripts and read the cited abstracts. The draft was then corrected. No person has checked this.

**What held.** All exact numbers for the bounds, Table 1 and the CLSI rule matched the agent's own binomial code. The shipped scripts reproduced the committed results. An independent simulation with 600 new fits agreed with every power quoted from the simulation. The arguments in Propositions 1 and 2 are correct. A second agent then checked the corrected text against the committed files; only wording changed, except that the one-tail bound is attained by a randomized test.

**What was wrong, and changed.**

- The draft said that no study had asked how much a verification of this size can show. Goossens et al. (2014), Hoffmann et al. (2026) and Beck et al. (2026) did. The claim is now limited to how many individuals any test needs, and how many are needed to confirm an interval.
- The draft said that shifts with a tail above about 10% are detected with about 40 individuals. That holds only when both tails are affected; with one affected tail, 40 individuals give a power of about 0.6 and 80 give about 0.84.
- The simulated population and the contamination setting were described incorrectly.
- The false rejection rate of the single-stage CLSI rule is 7.5% (0.0755), not 7.6%.
- The draft said that its supplement reported every planned test, and it did not. The supplement is replaced by `simulated/all_tests.csv`, which does.

**What was added.** The sample size of the ordinary one-tail test (339 to 405), and the bound for two tails: when both tails are checked, no level-0.05 test has 80% power against both one-tail changes with fewer than 417 individuals.

**What was not checked.** The text of the CLSI guideline and of Goossens et al. (2014), neither of which could be read, and the validity results for the conformal tests, which the manuscript no longer relies on.
