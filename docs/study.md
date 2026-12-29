# What does a missed issue cost?

## OutcomeBench • Financial support routing

A system can reduce errors by asking humans to handle almost everything. We compared seven routing policies to measure that trade-off. The most cautious learned policy made one false closure in 300 evaluation decisions, but sent 290 to review. This result offers little evidence for autonomous deployment.

## Study design

We paired 24 fictional ledger records with five BANKING77 questions per workflow. Three workflows covered duplicate charges, pending payments and missing refunds. Each of the 120 pairs received five seeded calls to Qwen2.5 0.5B Instruct Q4_K_M at temperature 0.4. The prompt supplied the workflow, record, policy and seven allowed labels. The model had three output tokens. We accepted exact letters after trimming whitespace.

The original 12 records supplied development data. Twelve additional records formed the evaluation split. Wording and underlying business rules overlap. The split measures transfer to different records within this benchmark. It cannot establish performance on new institutions or unseen customer language.

## Evaluation decisions

```text
Policy                 Matched     Reviews     False closes     Labor / issue
All review               125         300              0             $3.00
Intent only               75           0            225             $5.63
Lookup                   200          25            100             $2.75
Guarded rules            250          75             50             $2.00
Qwen                      37          77            213             $6.10
Qwen + checks            100         133            157             $5.26
Risk router              123         290              1             $2.93
```

A match means the designated routing action was selected. A correct referral counts as both a match and a review. Invalid model responses count as reviews and mismatches. Every wrong automated status counts as a false closure. This is a simulated routing outcome. No funds moved and no actual customer resolution was observed.

# What changed the decision?

## Evidence checks and prediction

Guarded rules check for explicit conflicts and overdue records before matching status phrases. The checked model defers when those rules return review. The learned router additionally estimates the chance of an incorrect automated status using logistic regression on workflow, model label, lookup agreement, text length and the word conflicting. It refers predictions above 40% risk. This threshold equates six minutes of direct review with fifteen minutes of expected correction weighted by error probability.

Among 223 automated model decisions on the evaluation split, the mean squared probability error (Brier score) was 0.0146 versus 0.0438 for a constant development error rate. This target is a wrong status, not observed human rework. The router still referred 96.7% of all cases. Its scores need independent calibration before operational use.

## A failure worth inspecting

An active authorization with an unavailable ledger requires review under our fictional policy. The guard recognizes explicit conflicts but misses unavailable evidence. It returns pending. This failure illustrates the fragility of matching exact language. The evaluation record remains unchanged so the failure is reproducible.

## Economics and uncertainty

At $30 per labor hour, six minutes per review and fifteen minutes per correction, adding checks to Qwen changed labor by −$0.84 per decision. The paired 95% percentile interval was −$1.76 to $0.00 after 10,000 resamples of the 12 evaluation records. Each record retained all five questions and five runs. The interval includes zero and describes sensitivity to this small case mix only.

Every error is assumed to return. With a 40% return rate, expected recovery labor equals direct review labor at the chosen durations. Lower return rates can make unsafe behavior look cheap by ignoring unresolved harm. The comparison omits infrastructure and delay costs. We recommend keeping these policies offline.

# How to test human rework

## What came from external sources

The first 100,000 rows of the retrieved CFPB bulk file contained 704 product names matching credit card. This file omitted complaint narratives. A separate archived sample provided 1,128 distinct credit card narratives after normalization. Phrase rules found 93 repeated-contact mentions, 152 refund mentions, 18 pending mentions and 10 duplicate-charge mentions. Categories overlap. These are language signals in selected complaints and cannot attribute problems to AI.

An audit of 97 tau2-bench banking reference tasks found 13 with agent transfer actions. Their full reference paths contained 1 to 37 actions. These counts describe annotated workflows. They do not measure human effort or model performance. Neither external source was joined to the fictional cases.

## Measurement plan

The browser exercise assigns six minimal and six evidence-rich handoffs per session. Order is shuffled and the starting condition is randomized. A reviewer can retrieve missing evidence before choosing an action. The export records elapsed time, ledger retrieval and action accuracy. No participant results are included here.

A follow-up study should balance issue difficulty across reviewers, measure time and accuracy together, and compare paired reviewer-level outcomes. Predefine the smallest useful time saving and an acceptable accuracy margin before recruiting. A faster session with more mistakes would not justify a launch.

## Reproducibility and limits

The 600 calls consumed 90,260 combined tokens. The 95th percentile inference time was 217 ms on this run. Only 19 of 60 evaluation pairs produced an identical parsed action across all five calls. Twenty-two of 300 evaluation responses were invalid. Next compare constrained decoding and a larger model on a newly frozen record set. The current findings apply only to this prompt, quantization and task.

Sources and run instructions are linked in the project repository. PolyAI BANKING77 (Casanueva et al., 2020), CFPB complaint data, Sierra Research tau2-bench and Qwen2.5 are credited in docs/sources.md.
