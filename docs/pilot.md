# When should a payment issue go to review?

## A controlled routing experiment

A payment can appear to be processing even when two ledger entries disagree. Can an automated support workflow avoid closing such cases by checking for conflicting evidence first? This pilot compares the routing decision and the resulting modeled labor cost.

## Design

The unit is one fictional issue. Four records each represent duplicate charges, pending payments and missing refunds. Each workflow uses one question from PolyAI BANKING77. The three questions supply context for readers. All four rules receive the workflow and record, so this experiment excludes intent recognition.

Each policy sees the same twelve records. Always review refers every issue. Intent only chooses a common answer for the workflow. Record lookup scans for status phrases. Guarded lookup first checks for conflicting or overdue records. A match requires the designated action for that record. A false closure occurs when the rule gives an incorrect automated answer.

## Observed decisions

Always review matched 5 of 12 expected actions. It avoided false closures but referred seven issues eligible for automation. Intent only matched 3 of 12 and incorrectly closed nine. Record lookup matched 10 of 12 and referred three. Guarded lookup matched all 12 and referred five.

The two changed decisions were cases 8 and 12. One record showed an active authorization, the other a processing credit. Both also showed conflicting ledgers. Checking status first suppressed the conflict. Checking the conflict first sent both to a person. No other decision changed.

## Interpretation

These are regression cases for a rule we designed. They show what changed and why. They cannot estimate error prevalence, customer satisfaction, verified resolution or performance on unseen cases.

# The break-even point for review

## Labor assumptions

The dashboard assigns six minutes to a direct review and fifteen minutes to correcting a false closure, including review. It assumes every false closure returns for correction. The wage is $30 per hour. All three inputs are illustrative. No employee time was observed.

## Reproducing the estimate

Record lookup requires three reviews and two corrections. That gives 3 × 6 + 2 × 15 = 48 minutes across twelve issues. Guarded lookup requires five reviews and zero corrections, or 30 minutes. At $0.50 per minute the modeled labor cost per issue falls from $2.00 to $1.25. The difference is $0.75 under these assumptions.

## When the conclusion changes

Let p be the fraction of missed cases that return, R the recovery minutes per return and D the direct review minutes. For the two changed cases, review reduces expected labor when p × R exceeds D. At fifteen and six minutes the break-even return rate is 40%. Below that threshold, ignoring an error can look cheaper because unresolved harm carries no labor charge.

This is why teams should report false closures alongside labor costs. The calculation excludes inference, infrastructure, delays and customer harm. The dashboard fixes p at 100%. To explore a lower return rate, enter p × R as average recovery minutes per error.

## Next experiment

Freeze the rules and independently label unseen case families. Add a model with a logged version and repeat runs. For cases requiring review, randomly assign reviewers to a minimal handoff or an evidence-backed handoff. Measure completion time and accuracy together. Group uncertainty estimates by issue family to avoid counting paraphrases as independent evidence.

## Reproduction and sources

Run python benchmark.py to recreate the decision log and SQL summary. The project includes the input attribution, exact records, rules and expected actions. Source text comes from PolyAI BANKING77 (Casanueva et al., 2020, CC BY 4.0). All transaction records and labor inputs are fictional.
