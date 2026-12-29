# OutcomeBench

**When does automated payment support create extra human work?**

[Research brief](docs/study.md) · [Reproduce the study](docs/reproduce.md) · [Model logs](results/model.jsonl) · [Data sources](docs/sources.md)

Compare seven policies, replay an individual decision, change labor assumptions and run a timed handoff exercise in the browser.

| 600 local model calls | 120 scenario–question pairs | 3 payment workflows |
|---|---|---|
| Qwen2.5 0.5B Instruct | Five trials per pair | Duplicate charges, pending payments and refunds |

**Key finding.** On 300 evaluation decisions the risk router reduced false closures from 213 to one by referring 290 decisions. Always show referral volume alongside error reduction. Costs are modeled and no employee time was measured.

### Run the dashboard

With Node 22, run `npm ci && node web/build.mjs` and open `dist/index.html`. The archived run needs no model download or API key.

```mermaid
flowchart TD
  A[BANKING77 + fictional ledgers] --> B[Qwen and rule policies]
  B --> C[Risk router and scoring]
  C --> D[PostgreSQL metrics]
  C --> E[Decision snapshot]
  F[CFPB and tau2 audits] --> E
  E --> G[React dashboard]
  E --> H[FastAPI replay]
```

Python 3.12 · PostgreSQL 16 · scikit-learn · React / TypeScript · FastAPI

The [original pilot](docs/pilot.md) is archived separately. All customer records are fictional or public examples. No banking actions are executed.
