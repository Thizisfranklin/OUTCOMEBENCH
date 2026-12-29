# OutcomeBench

**[Launch OutcomeBench ↗](https://thizisfranklin.github.io/OUTCOMEBENCH/)**   ·   [Read the paper](docs/OutcomeBench.pdf)   ·   [Explore the data](https://thizisfranklin.github.io/OUTCOMEBENCH/decisions.csv)

### If a support bot closes more tickets, who finishes the work?

A customer asks about a refund. The ledger says *processing*, but the deadline has passed. The bot can give an accurate status and still leave the customer with an unresolved problem.

OutcomeBench lets a support lead test a routing change before rollout. Compare mistakes with human workload, inspect the records behind a failure and export the evidence a reviewer would need.

[Download for offline use](https://raw.githubusercontent.com/Thizisfranklin/OUTCOMEBENCH/main/exports/OutcomeBench.html) · [Run the API](docs/reproduce.md) · [Tableau and Power BI guide](docs/operations.md#tableau-and-power-bi)

The browser replays saved decisions without a login or API key. No personal banking data is required.

## A release decision

**Hold the change.** I forced the model to choose a valid response. Formatting errors fell to zero, but more cases closed incorrectly. The original system sent unreadable answers to a person.

| Configuration | Correct actions | Invalid outputs | Human reviews | Incorrect closures |
|---|---:|---:|---:|---:|
| Qwen 0.5B | 37 | 22 | 77 | 213 |
| Same model, restricted output | 37 | 0 | 55 | 235 |
| Qwen 1.5B | 56 | 1 | 1 | 243 |
| 1.5B with examples and workflow-specific choices | 184 | 0 | 69 | 107 |
| Rules with escalation checks | 250 | 0 | 75 | 50 |

Each row covers **300 decisions** on 12 fictional records, five questions per record and five trials per question. Correct referrals count in both the first and third columns. The examples were added after inspecting these cases. That result needs a fresh test set. Costs are modeled.

## Try the overdue refund

1. In **Overview**, choose **Qwen + examples** and open the refund beyond its deadline. All 25 variations closed incorrectly.
2. In **Case simulator**, set the ledger to **consistent**. Toggle **Past the resolution deadline** and export the handoff.
3. In **Cost simulator**, reduce the return probability. Watch how unresolved problems can make an unsafe policy look inexpensive.

## How it works

```mermaid
flowchart TD
  A["Banking questions + fictional ledgers"] --> B["Run models and rules on the same cases"]
  B --> C["Check each action against the expected outcome"]
  C --> D["Review errors and referrals"]
  C --> E["Estimate correction costs"]
  D --> F["Decide whether to release"]
  E --> F
```

**1,500 local model calls · 10 policies · 3,000 evaluation rows.** [Methods and sources](docs/sources.md) · [Automation and deployment](docs/operations.md) · [Model logs](results)

I started OutcomeBench over a weekend break while preparing for an internship. I wanted to practice the decision I’d face on a small product team. When the model looks better on one metric, what evidence would make me stop a rollout?

*Franklin Osualaaham · Independent project*
