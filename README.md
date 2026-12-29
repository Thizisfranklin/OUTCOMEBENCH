# OutcomeBench

[**Open the model lab**](https://thizisfranklin.github.io/OUTCOMEBENCH/#lab) · [Try a CSV](https://thizisfranklin.github.io/OUTCOMEBENCH/#upload) · [Business report](https://thizisfranklin.github.io/OUTCOMEBENCH/report.html) · [Research brief](docs/OutcomeBench-V2.pdf)

### If a support bot closes more tickets, who finishes the work?

A refund is still processing after its promised date. The bot reports the status correctly and closes the ticket. Who notices that a human should have stepped in?

OutcomeBench tests payment support decisions against fictional ledgers. Compare a model’s answers with and without retrieved policy excerpts, inspect a failure, then estimate how many hours a team would spend reviewing and correcting answers.

## What changed with retrieval?

Direct prompt → prompt with two retrieved policy excerpts

| Model | Correct | Reviews | Incorrect closures |
|---|---:|---:|---:|
| Qwen 1.5B | 14 → 31 | 12 → 5 | 39 → 29 |
| Qwen 3B | 20 → 37 | 17 → 16 | 30 → 18 |
| Phi-3 Mini | 12 → 24 | 0 → 2 | 48 → 36 |
| Llama 3.2 3B | 14 → 25 | 0 → 2 | 46 → 35 |

Each configuration sees the same 60 records. A correct decision matches the reference action, including a required referral. Costs are scenarios. The models run locally during research and the site replays their recorded answers.

## Try it

- In **Model lab**, choose a model and select **Next disagreement**. Check the two excerpts against the ledger.
- In **Business report**, change how often errors return. Estimate the staffing burden under an error ceiling.
- In **Batch triage**, try five examples or drop a fictional CSV. A three-category classifier and review rules run in your browser. Never enter real customer information.

```mermaid
flowchart TD
    A[Questions and fictional ledgers] --> B[Direct model response]
    A --> C[Response with retrieved policy]
    B --> D[Compare with expected action]
    C --> D
    B --> E[Estimate risk and refer uncertain cases]
    C --> E
    E --> D
    D --> F[Audit errors and staffing estimates]
```

[Reproduce the study](docs/v2.md) · [Tableau CSV](https://thizisfranklin.github.io/OUTCOMEBENCH/evaluation.csv) · [Docker and API](docs/reproduce.md) · [Original study](docs/OutcomeBench.pdf) · [Sources](docs/sources.md)

I started OutcomeBench over a weekend break while preparing for an internship. I wanted to practice making a release decision when a better model score might mean more work for the operations team.

*Franklin Osualaaham · Independent project*
