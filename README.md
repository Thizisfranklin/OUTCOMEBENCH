# OutcomeBench

[**Model lab**](https://thizisfranklin.github.io/OUTCOMEBENCH/#lab) · [**Business dashboard**](https://thizisfranklin.github.io/OUTCOMEBENCH/report.html) · [**Try five cases**](https://thizisfranklin.github.io/OUTCOMEBENCH/#upload) · [**Research paper**](docs/OutcomeBench-V2.pdf) · [**Experiment log**](docs/runs.md)

![Comparing human review at 360 minutes with the lowest modeled workload at 366 minutes for 60 cases](docs/workload.svg)

**Release decision — keep human review.** Giving four language models access to payment policies reduced incorrect closures across all four. Even the configuration with the lowest estimated workload left 18 of 60 cases incorrectly closed. Under the study’s assumptions, correcting those errors and handling referrals took six minutes longer than reviewing every case upfront.

I built OutcomeBench to answer a question a support lead faces before turning on automation. **If the dashboard says a ticket is closed, how much work is still waiting for someone else?**

## Follow one refund

A customer has waited a week for a refund. The merchant has already been contacted. The fictional ledger says the reimbursement is outstanding after the promised date.

| Who is looking? | What they see in case 50 |
|---|---|
| Customer | The money still hasn't arrived. |
| Support agent | Qwen 3B answered **posted**. The ledger contains no evidence that the money arrived. |
| Policy reviewer | Rule R3 says an overdue refund requires review. With the policy excerpts, the same model chose **human review**. |
| Operations lead | The referral adds six visible minutes. A wrong closure would cost fifteen minutes if the customer came back. |

[Open Model lab](https://thizisfranklin.github.io/OUTCOMEBENCH/#lab), choose **Qwen 3B** and select **Refund · 50**. Compare the two answers with the retrieved excerpts. The [source record](v2/cases.json) uses zero-based ID 49. The [direct](v2/q3.jsonl#L50) and [retrieval](v2/q3_rag.jsonl#L50) logs preserve both responses.

## What changed across 60 cases?

I paired 60 new fictional ledger records with public BANKING77 questions across duplicate charges, pending payments and refunds. Each model saw the same cases twice. The second prompt included the two policy passages with the most word overlap within the supplied workflow. This is a simple form of retrieval-augmented generation (RAG).

![Incorrect closures with direct prompts and policy retrieval for Qwen 1.5B, Qwen 3B, Phi-3 Mini and Llama 3.2 3B](docs/closures.svg)

| Model | Correct actions | Sent to review | Incorrect closures |
|---|---:|---:|---:|
| Qwen 2.5 1.5B | 14 → 31 | 12 → 5 | 39 → 29 |
| Qwen 2.5 3B | 20 → 37 | 17 → 16 | 30 → 18 |
| Phi-3 Mini | 12 → 24 | 0 → 2 | 48 → 36 |
| Llama 3.2 3B | 14 → 25 | 0 → 2 | 46 → 35 |

Each arrow goes from the direct prompt to retrieval. A correct action matches the reference policy. When that policy requires a human, a referral counts as both a review and a correct action. An incorrect closure occurs when the model gives the wrong automated answer.

**Retrieval fixed 53 incorrect closures and introduced eight new ones.** Across 240 paired responses, the average incorrect closure rate fell by 18.8 percentage points. The 95% paired bootstrap interval was a reduction of 11.7 to 26.2 points. I resampled ledger records within workflow, keeping each record’s model responses together. The four models saw the same 60 cases.

## The staffing decision

The [business dashboard](https://thizisfranklin.github.io/OUTCOMEBENCH/report.html) lets a support lead change incoming volume, hourly cost, the share of errors that return and the maximum acceptable error rate.

| Routing policy | Direct review | Correction if every error returns | Total |
|---|---:|---:|---:|
| Review every case | 60 × 6 min | 0 | **360 min** |
| Qwen 3B with retrieval | 16 × 6 min | 18 × 15 min | **366 min** |
| Qwen 3B with retrieval and XGBoost | 39 × 6 min | 9 × 15 min | **369 min** |

The XGBoost filter halved incorrect closures by referring another 23 cases. That trade costs three additional minutes in this scenario. It still leaves nine errors. **None of the 16 configurations met a 5% incorrect closure ceiling.**

Try lowering **Errors returning** to 50%. The estimated workload for Qwen 3B with retrieval drops to 231 minutes. The model still made 18 incorrect closures. A customer who gives up can look like a saving in the staffing report.

## How the system works

```mermaid
flowchart TD
  A["Public questions + fictional ledgers"] --> B["Direct prompt"]
  A --> C["Retrieve two policy excerpts"]
  C --> D["Policy-assisted prompt"]
  B --> E["Compare the two responses"]
  D --> E
  E --> F["Estimate error risk"]
  F --> G["Refer if risk exceeds 40%"]
  B --> H["Score against reference actions"]
  D --> H
  G --> H
  H --> I["MLflow experiment log"]
  H --> J["Model lab and staffing report"]
```

**Research pipeline.** I ran four quantized models locally using llama.cpp. Two prompts × four models × 84 records produced 672 inference calls. The 24 development records trained the risk filters. Scoring four routing methods per model on 60 test records produced [960 evaluation rows](https://thizisfranklin.github.io/OUTCOMEBENCH/evaluation.csv). The website replays those decisions.

**Upload pipeline.** [Batch triage](https://thizisfranklin.github.io/OUTCOMEBENCH/#upload) runs a separate TF-IDF logistic classifier and review rules in the browser. Try the sample or import up to 500 fictional cases. The classifier identified the category of 119 out of 120 questions across three known categories. That measures intent recognition. It says nothing about whether a refund arrived. Keep real customer data out of the demo.

**Risk filters.** I compared logistic regression and XGBoost against a constant prediction of the development error rate. On 215 automated retrieval proposals, the constant baseline had the lowest Brier score (0.2481 versus 0.2615 and 0.2497 respectively). Lower means less squared probability error. I would keep the learned scores experimental.

## Explore the implementation

| Component | Open it | What is available |
|---|---|---|
| Business intelligence | [Live report](https://thizisfranklin.github.io/OUTCOMEBENCH/report.html) · [Tableau CSV](https://thizisfranklin.github.io/OUTCOMEBENCH/evaluation.csv) | Rebuilt on release. No Tableau subscription required. |
| RAG | [Policy cards](v2/policy.json) · [Retriever and prompts](v2/infer.py) | Inspect the evidence supplied to each model. |
| MLflow | [16 recorded runs](docs/runs.md) · [Scoring code](v2/evaluate.py) | Browse run IDs and metrics. The full tracking UI runs locally. |
| Docker and FastAPI | [Dockerfile](Dockerfile) · [API routes](research/api.py) · [HTTP tests](https://github.com/Thizisfranklin/OUTCOMEBENCH/actions/workflows/check.yml) | Run the container locally or inspect the automated test. |
| Storage | [Database operations](docs/operations.md) | PostgreSQL is tested in CI. The separate private workspace can save aggregate case and review counts. Public visitors have no database access. |
| Render | [Blueprint](render.yaml) · [Deployment guide](https://render.com/docs/infrastructure-as-code) | Optional API deployment. The public demo runs on GitHub Pages. |
| Monitoring | [Weekly checks](https://github.com/Thizisfranklin/OUTCOMEBENCH/actions/workflows/monitor.yml) | Checks page availability and published data against the repository. |

**Hugging Face weights** · [Qwen 1.5B](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) · [Qwen 3B](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF) · [Phi-3 Mini](https://huggingface.co/microsoft/Phi-3-mini-4k-instruct-gguf) · [Llama 3.2 3B](https://huggingface.co/bartowski/Llama-3.2-3B-Instruct-GGUF) · [Pinned versions and commands](docs/v2.md)

<details>
<summary><strong>Run the app or reproduce the research</strong></summary>

From the repository root, start the dashboard and API with Docker.

```sh
docker build -t outcomebench .
docker run --rm -p 127.0.0.1:8000:8000 outcomebench
```

Open [the local application](http://localhost:8000) or [interactive API documentation](http://localhost:8000/docs). The container includes saved results. No model download is required.

For the research workflow, use a separate Python 3.12 environment.

```sh
python -m pip install -r v2/requirements.txt
python -m v2.evaluate --track
python -m v2.paper
python -m v2.figures
mlflow ui --backend-store-uri sqlite:///mlflow.db --host 127.0.0.1
```

Open [local MLflow](http://127.0.0.1:5000). Replaying the saved predictions creates new run IDs. For fresh inference, follow the [model instructions](docs/v2.md#rerun-inference-optional).

</details>

## What would change the decision?

I would run a trial alongside human agents before letting the model close tickets. Independent reviewers would label actions without seeing model recommendations. I would then measure actual handling time and repeat contacts, including cases reopened under new ticket IDs.

The current evidence comes from constructed ledgers and author-written reference actions. The workflow is supplied to each language model. The labor model assumes successful human review and excludes infrastructure costs, customer harm and waiting time. These results support a decision about this experiment. They cannot establish savings at a bank.

[Current paper](docs/OutcomeBench-V2.pdf) · [Earlier study on constrained answers](docs/OutcomeBench.pdf) · [BANKING77 attribution](data/README.md) · [Methods and limitations](docs/v2.md)

---

I started OutcomeBench over a weekend break while preparing for an internship. I wanted to practice a decision I expected to face on a product team. When a model improves on a benchmark, what evidence would still make me hold the release?

**Franklin Osualaaham** · Independent applied research
