# OutcomeBench

**When is a human review cheaper than correcting an automated answer?**

Compare four routing policies across duplicate charges, pending payments and missing refunds. Inspect each decision, vary labor assumptions and export the filtered results.

[Open the dashboard source](docs/index.html) · [Pilot brief](docs/pilot.md) · [Data provenance](data/README.md) · [Results](docs/results.json)

| Development pilot | Cases | Decisions | False closures |
|---|---:|---:|---:|
| Record lookup → guarded lookup | 12 matched | 48 across all policies | 2 → 0 |

The rules were designed on these fictional cases. Costs are modeled. The published run contains no LLM or human performance measurements.

### Run locally

Download and open **docs/index.html** directly, or rebuild from the repository root with Python 3.10+ and its standard library.

```sh
python benchmark.py
python -m unittest discover -s tests
```

```mermaid
flowchart LR
 A[Questions + records] --> B[Python policies]
 B --> C[SQLite scoring]
 B --> D[Decision log]
 D --> E[Interactive report]
```

**Optional experiment** · With a running local Ollama server, use `python benchmark.py --model MODEL_TAG` for a fifth policy. This replaces local outputs. Keep a copy, then rerun without the flag to restore the baseline before testing. No API key is required.
