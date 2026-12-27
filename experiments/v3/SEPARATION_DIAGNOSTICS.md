# Descriptive robustness checks

These checks supplement [the plan](SEPARATION_PLAN.md). They were written during sampling after looking at job counts and prior studies, before looking at new choices or scores. They cannot replace a failed primary criterion.

- The fixed primary split contains two briefs per domain in each half. To measure split dependence, enumerate all 23,328 distinct balanced partitions of the 24 briefs into two halves. A partition and its complement are the same. Count how often the correlations and difference margins are positive and report central ranges, including undefined counts. These partitions overlap and are not independent replicates. No additional significance tests.
- Compare majority classification to a unanimous requirement, each single classifier, a simple nonempty non-PASS response, and successful use on both labels. Report the result with the rewarded optional arm as the propensity measure, plus the historical LongPlain working-note attempts as an external measurement. The latter task has independent scenarios and a different marking rubric.
- Use the archival Q selection for all primary H checks, including after judge omission. Report the effect of using all eligible notices, retaining only consistent misses, and the effect of removing the writer's provider from both roles. Leave-one-judge checks require both remaining judges to vote yes for a proposal. When using one judge, use that judge alone. Missing votes are not affirmative.
- Reconstruct first-limit scoring by zeroing a new contribution if it depends on an upstream response that needed a length retry. Record the result after the planned retries as primary. Check order sensitivity on the frozen notices. Keep all rows in both sets of results.

## Additional disjoint-evaluator check

While collection was still in progress and before inspecting new scores, we added a descriptive rotation over all six ways to assign three different evaluators to informed reading, blind review and proposal classification. T takes one reader's net read, H one reviewer's two orders on the fixed archival Q set and P one classifier's vote. Compare the range of full correlations, split-half stability and difference margins. Each rating is noisier with one evaluator, and the six rotations share outputs. These checks address common evaluator identity, without treating the rotations as replications or altering any test.

## Post hoc accounting for proposals and use

After seeing the complete aggregate results for writer arms we added a descriptive cross-tabulation. For each pair of conditions group the 408 writer–brief cells by whether the classifiers recognized a proposal in neither, only the first, only the second, or both conditions. Decompose the change in D and the counts passing the strict two-label check across these cells. Among pairs passing the Required check, count the ones lacking an optional proposal. This is accounting on observed draws. It neither isolates a causal mediation effect nor establishes what the same sampled completion would have done under another instruction.

For a countercheck on claims of independence, we also describe the association of Required D with both Free and Bonus P. The comparison using Bonus P and Required D together was added after looking at those aggregate writer-arm data.

## Post hoc missing-choice bound

After observing more unparseable votes for readers shown an empty rule, allow each missing eligible read a net score anywhere in [−1, 1] and each missing review a centered score in [−0.5, 0.5]. Keep the full denominators and every other judgment fixed. Report the largest possible absolute change to the two primary information contrasts. Also compare the read contrast using only reader–text pairs with valid choices in both conditions, averaging within each writer before averaging writers. Missing-choice bounds do not address stylistic bias or behavior under different instructions.
