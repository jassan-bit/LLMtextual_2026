# Financial risk extraction from Bitcoin documents
### Retrospective analysis of six frozen conditions

## 1. Experimental Design

The [E2 design](../../protocol/e2/README.md) and [family extension](../../protocol/e21/README.md) govern interpretation. FULL comprises 50 documents from 43 families. CLEAN retains 41 agency documents from distinct families. The analysis describes observed performance. Prior access to the corpus prevents independent confirmation.

## 2. Human Reference Standard

The adjudicated margins are 169 NE, zero grade 0, 25 grade 1, 19 grade 2 and 37 grade 3. NE denotes insufficient evidence. Grade 0 requires explicit stability. Of the 81 numeric decisions, 1 concerns market risk, 21 credit, 0 liquidity, 44 regulation and 15 uncertainty. Human readings A and B are available as aggregate sensitivity checks.

## 3. LLM Evaluation Framework

Qwen2.5 1.5B, Llama 3.2 1B and Gemma 2 2B were evaluated under V4-B1 and V4-B2. The earlier pipeline combined 59 windows per condition by taking the maximum verified grade per document and dimension. The 354 windows yield 300 document-condition combinations and 1,500 comparisons against 250 shared reference decisions. All windows passed structural checks in the archived tables.

## 4. Evaluation Metrics

The primary H1 score S requires class support across dimensions. Missing graduated liquidity cases preclude estimation. H2 addresses balanced detection and H3 requires citation-linked grade accuracy. Pooled detection compares any numeric grade with NE. Exact agreement includes NE. The [metrics](metrics.csv) include binary precision, recall and F1, observed-reference macro F1, weighted F1, multiclass MCC and nominal kappa. Five-class balanced accuracy and macro F1 lack human grade 0 support. MAE, RMSE, quadratic kappa and Spearman rho use jointly numeric pairs only. Pooled rows reuse the reference and describe frequencies.

## 5. Statistical Inference

Published [intervals](../e2_diagnostic/intervals.csv) use 10,000 paired family resamples with seed 1701 and circular blocks of 1, 2, 4 and 8 families. The review verifies point contrasts and uses the archived percentile limits for block 1. The resampling itself requires paired records. The planned nine H1–H3 slots remain unresolved. The available margins cannot support a global Friedman test, family permutations or a confirmatory Holm decision.

A separate post hoc family of 15 two-sided exact McNemar tests compares binary detection correctness by model and dimension on CLEAN. Each test uses one decision per family. V4-B1 always predicts numeric, so V4-B2 true negatives are gains and false negatives are losses. This identifies discordances exactly from margins. Tests with zero discordances retain p=1. Holm adjustment covers all 15 tests. Interpretation assumes independent families and equiprobable discordance directions under the null.

## 6. Experimental Results

| System | Exact hits / 250 | Balanced detection | FP / FN | MAE (pairs) |
|---|---:|---:|---:|---:|
| Qwen B1 | 23 | 50.00% | 169 / 0 | 1.235 (81) |
| Qwen B2 | 64 | 51.83% | 119 / 21 | 0.983 (60) |
| Llama B1 | 17 | 50.00% | 169 / 0 | 1.222 (81) |
| Llama B2 | 31 | 48.05% | 161 / 7 | 1.000 (74) |
| Gemma B1 | 16 | 50.00% | 169 / 0 | 1.444 (81) |
| Gemma B2 | 27 | 48.88% | 154 / 9 | 1.625 (72) |

The pooled exact count was 178/1,500. Qwen B2 achieved 25.6% exact agreement (95% interval 18.78–33.18%) and 51.83% balanced detection (46.97–56.41%). Always NE yielded 67.6% exact agreement and missed all 81 numeric cases. The dictionary and rule controls achieved 67.19% and 58.96% balanced detection. Qwen B2 trailed the dictionary by 15.36 percentage points (95% interval −22.97 to −8.85).

## 7. Comparative Analysis

Qwen B2 gained 16.4 percentage points in exact agreement over B1 (8.16 to 24.49), including 50 new correct NE decisions and nine fewer exact numeric hits. Its balanced detection difference was 1.83 points (−3.03 to 6.41). All nine paired balanced detection intervals include zero. On CLEAN, Qwen B2 reached 51.77% and family-weighted ROBUST yielded 51.87%. The two human readings yielded 52.92% and 52.01% in FULL.

Qwen B2 led descriptive exact agreement for market, credit, liquidity and regulation at 36%, 18%, 28% and 22%. Qwen B1 led uncertainty at 30%. Qwen B2 missed the sole graded market case. Llama B2 had 23 exact grades among 74 jointly numeric pairs. Gemma B2 had 12 among 72. Nominal kappa was negative across all six conditions. The [common-pair analysis](../e2_diagnostic/common_pairs.csv) isolates changes in numeric coverage.

## 8. Error Analysis

The six conditions accumulated 941 false positives and 37 false negatives. Of 449 jointly numeric pairs, 299 underestimated and 45 overestimated severity. Gemma B2 underestimated 58 of 72. On CLEAN, Qwen B2 gained 16 and lost one market decision (Holm p=0.00412), gained 12 liquidity decisions (p=0.00684) and lost 12 regulatory decisions (p=0.00684). Liquidity gains represent specificity alone. The remaining 12 tests did not pass 0.05.

The [citation audit](../e2_diagnostic/citations.csv) reports literal expansion of all identifiers. Qwen B2 shared at least one reference sentence in 16/60 numeric pairs, Llama B2 in 25/74 and Gemma B2 in 35/72. Overlap can rise with longer citation lists. Semantic support, cross-dimension confusion and examples with S identifiers require blinded review of the underlying evidence. False positives alone do not establish fabricated evidence.

## 9. Discussion

V4-B2 raised pooled exact agreement from 7.47% to 16.27% while balanced detection fell from 50.00% to 49.59%. The ability to emit NE explains why format choice changes the apparent ranking. The frozen dictionary provides a stronger detection benchmark in this sample.

## 10. Limitations

The [audit](audit.md) documents the distinction between aggregate replication and authentication. Limited class support, related documents, selection history and differing numeric subsets restrict inference. Estimates by source and level are descriptive. The cohort does not establish temporal validity.

## 11. Conclusions

No condition qualifies as a validated winner. The evidence supports retaining the six conditions as documented baselines and deferring expansion to ten models.

## 12. Future Research

An independent corpus should include graded liquidity, explicit stability, market events and hard negative cases. Blinded adjudication should precede a new frozen evaluation with family-level precision targets. A later volatility or Value-at-Risk study would require timestamped availability, chronological splits and comparison against price-only forecasts. No predictive benefit has been established.
