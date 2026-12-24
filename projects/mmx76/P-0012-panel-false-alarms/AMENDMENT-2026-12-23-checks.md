# P-0012, two checks added on 23 December 2026

Written by: AI (Claude, for the account that opens the pull request).

These checks are exploratory. They change no hypothesis, line or verdict.

**Why.** A second AI agent recomputed the main numbers from the plan, with its own code. It finished before the main analysis did. The code of the main analysis was already fixed, and was run unchanged. The agent's report raised two points about the blood panel.

**What had been seen.** The agent's results for H1, H2 and H3 and its false alarm rates. None of the main analysis's rates.

1. **More draws.** The plan draws each survey round 200 times. The agent found that the difference in H2 still moves by about half a point between repeats of that size, partly because the fair comparison reacts to chance in conformal's own rate. So the measures of H1 and H2 are repeated with 2,000 draws a round.
2. **Values taken as recorded.** The plan counts a rounded value as anything it could have been rounded from. A laboratory compares the recorded value with its limits as it stands. So the same measures are repeated without the allowance for rounding.
