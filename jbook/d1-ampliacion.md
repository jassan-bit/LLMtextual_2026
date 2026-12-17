# Event coverage and prospective power

## Observed reference

The authenticated D1-R1-ADJ-v1 calibration set contains 250 decisions. Its 81 numerical decisions comprise one market, 21 counterparty, zero liquidity, 44 regulatory and 15 uncertainty grades. Grade zero never occurs. A short interval (17 h 29 min), prior exposure, AI assistance and a single adjudicator limit interpretation. The historical agreement of 90% measures within-rater repeatability.

The evidence score averages ten rates, one valid NE rate and one exact, supported numerical rate per dimension. The numerical liquidity rate is undefined. Removing that dimension or pooling enriched cases would change the estimand. No D1 subset can support the complete score.

## Joint support

Let $X_d$ count graded cases among $n$ independent events, with common probability $p_d$ within each dimension. The following bound requires no independence across dimensions.

$$
q_d(k)=P(k\le X_d\le n-k),\qquad
P(\text{all ten cells reach }k)\ge\max(0,1-\sum_d[1-q_d(k)]).
$$

For equal prevalence of 1%, 2%, 5% and 10%, the first sizes meeting the 95% lower bound are respectively 459, 228, 90 and 44 events for one case per cell. For ten cases they increase to 1,874, 935, 371 and 183. These thresholds describe assurance under sampling assumptions. An event with multiple documents contributes one independent unit.

## Prospective simulations

Each setting used 10,000 CPU trials. Three exchangeable positions each contributed one primary comparison against 0.5 and two paired comparisons. Two-sided normal tests of family influence estimates retained nine Holm positions. A positive sign was required. The alternative sets all contrasts to +0.05. The table shows the lowest marginal primary power, simultaneous primary power, and the probability of any two-sided rejection under a separate global null.

|Numerical prevalence|Events|Minimum|Joint|Null error|
|---|---:|---:|---:|---:|
|30% throughout|100|.2561|.0467|.0677|
|30% throughout|400|.9512|.8843|.0512|
|30% throughout|500|.9869|.9654|.0527|
|M 2%, L 5%|700|.6051|.3078|.0773|
|M 2%, L 1%|700|.2881|.0591|.1551|
|M 2%, L 1%|2,000|.8464|.6628|.0727|

Rare scenarios set C, R and U to 42%, 88% and 30%. At 700 families with 1% liquidity the favorable-sign null error was .0565. Mean bounds for retaining all denominators in every one of 10,000 bootstrap samples were .1644 and .1691. Sparse-sample power cannot justify confirmation under this calibration. A stronger common shock reduced minimum power at 400 balanced events to .7166. These scenarios do not estimate actual model performance.

## Acquisition and decision

The [locked plan](https://github.com/jassan-bit/LLMtextual_2026/blob/077700dc3405950d7b546ddcb3ff03f756aaf646/protocol/phase3d/PLAN.md) limits discovery to 30 URLs. Of these, 28 yielded rendered captures. Screening identified two prior publications and grouped all leads into 13 provisional blocks. Historical linkage and permitted use remain unresolved. Zero new texts were admitted.

A conditional pilot would first freeze the frame, then sample 100 events proportionally by source and period and target 50 disjoint rare events. Repeating 40 and 20 randomly selected readings gives 210 forms. Estimates must remain separate. Projected effort is 90 hours before screening and adjudication. With 25 long legal texts, the scenario mean is 2,135 window calls across three models and two formats. No inference or annotation began.

[Audit and data](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/phase3d) · [Code and notebook](https://github.com/jassan-bit/LLMtextual_2026/tree/main/phase3d) · [Cluster inference methods](https://doi.org/10.3368/jhr.50.2.317)
