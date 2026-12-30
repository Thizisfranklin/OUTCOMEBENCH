# OutcomeBench

**How much work does a support bot leave behind when it closes a ticket?**

[**Launch the app ↗**](https://outcomebench.onrender.com/) · [Business dashboard](https://outcomebench.onrender.com/report.html) · [FastAPI docs](https://outcomebench.onrender.com/docs) · [Research paper](docs/OutcomeBench-V2.pdf) · [Run history](docs/runs.md)

I’ve always been curious about how systems make decisions. One AI interaction stuck with me because the system assumed something I hadn’t told it. I wondered what would happen if a support bot made the same kind of assumption about a missing refund. Would anyone notice once it marked the ticket closed?

During winter break before my internship, I built OutcomeBench to trace that mistake from the model’s answer to the work a support team would have to do afterward.

![Estimated staff time for 60 fictional cases, 360 minutes for human review and 366 for the lowest-workload model](docs/workload.svg)

**My decision was to keep human review.** Giving the models relevant policy excerpts reduced incorrect closures by **18.8 percentage points** on average. But even the model with the fewest incorrect closures made **9 in 60 cases**, three times the study’s illustrative limit of three. No configuration saved staff time if every error came back for correction.

## Try one refund in three views

A merchant has initiated a refund. The promised date has passed, and the money is still missing.

1. **Inspect the evidence.** In [Model lab](https://outcomebench.onrender.com/#lab), choose **Qwen 3B → Refund · 50**. The model said the refund had posted. After seeing the policy excerpts, it referred the case to a person. Compare the [original response](v2/q3.jsonl#L50) and [response with policy](v2/q3_rag.jsonl#L50).
2. **Test the handoff.** In [Batch triage](https://outcomebench.onrender.com/#upload), click **Try five sample cases**. The overdue refund goes to review. This interactive tool uses a trained intent classifier and explicit review rules. Uploaded messages stay in the browser. Use fictional data only.
3. **Estimate the workload.** In the [business dashboard](https://outcomebench.onrender.com/report.html), set incoming volume to **60**, select **Qwen 3B / Retrieval** and reduce **Errors returning** from 100% to 50%. Estimated labor falls from **366 to 231 minutes**. All 18 incorrect closures are still there.

## What the experiment found

I paired 60 fictional ledger records with public [BANKING77 questions](data/README.md) about duplicate charges, pending payments and refunds. Each model received the workflow and the same ledger twice. On the second pass, a retriever added the two policy excerpts sharing the most words with the ledger. This is a simple form of retrieval-augmented generation (RAG).

![Incorrect closures with direct prompts and policy retrieval for Qwen 1.5B, Qwen 3B, Phi-3 Mini and Llama 3.2 3B](docs/closures.svg)

| Model | Correct actions | Sent to review | Incorrect closures |
|---|---:|---:|---:|
| Qwen 2.5 1.5B | 14 → 31 | 12 → 5 | 39 → 29 |
| Qwen 2.5 3B | 20 → 37 | 17 → 16 | 30 → 18 |
| Phi-3 Mini | 12 → 24 | 0 → 2 | 48 → 36 |
| Llama 3.2 3B | 14 → 25 | 0 → 2 | 46 → 35 |

Each arrow goes from the direct prompt to retrieval. A correct action matches the reference policy. When that policy requires a human, a referral counts as both a review and a correct action. An incorrect closure occurs when the model gives the wrong automated answer.

**Retrieval fixed 53 incorrect closures and introduced eight new ones.** Across 240 paired responses, the average incorrect closure rate fell by 18.8 percentage points. The 95% paired bootstrap interval was a reduction of 11.7 to 26.2 points. I resampled ledger records within workflow, keeping each record’s model responses together. The four models saw the same 60 cases.

## What changed for the support team?

I compared two ways to spend staff time. A direct review takes six minutes in the simulation. Correcting an incorrect closure takes fifteen minutes if the customer returns.

| Routing policy | Direct review | Correction if every error returns | Total |
|---|---:|---:|---:|
| Review every case | 60 × 6 min | 0 | **360 min** |
| Qwen 3B with retrieval | 16 × 6 min | 18 × 15 min | **366 min** |
| Qwen 3B with retrieval and XGBoost | 39 × 6 min | 9 × 15 min | **369 min** |

The XGBoost filter sent 23 more cases to review and prevented nine incorrect closures at a modeled cost of three additional minutes. That is a trade worth investigating. It still leaves nine mistakes, and neither learned filter beat a constant baseline at predicting the probability of error. [See all 16 runs](docs/runs.md).

## What runs in the cloud?

```mermaid
flowchart TD
    A["Local experiment · four language models"] --> B["Saved decisions and evaluation CSV"]
    B --> C["React model lab and BI dashboard"]
    D["Render · Docker container"] --> C
    D --> E["FastAPI · live endpoints"]
    E --> F["Rule-based triage and benchmark replay"]
    G["Fictional CSV in your browser"] --> H["Intent classifier and review rules"]
    H --> I["Download decisions locally"]
```

| Component | Where to inspect it | What it does |
|---|---|---|
| Render deployment | [Live service](https://outcomebench.onrender.com/) · [Blueprint](render.yaml) · [Dockerfile](Dockerfile) | Runs the Python API and serves the compiled React app from one container. |
| FastAPI | [Interactive docs](https://outcomebench.onrender.com/docs) · [OpenAPI schema](https://outcomebench.onrender.com/openapi.json) · [Source](research/api.py) | Accepts structured evidence, applies review rules and replays saved benchmark decisions. |
| BI reporting | [Live report](https://outcomebench.onrender.com/report.html) · [Tableau or Power BI CSV](https://thizisfranklin.github.io/OUTCOMEBENCH/evaluation.csv) | Custom dashboard for cost, review capacity and error thresholds. No BI subscription required. |
| Testing and monitoring | [GitHub Actions](https://github.com/Thizisfranklin/OUTCOMEBENCH/actions) · [Health endpoint](https://outcomebench.onrender.com/api/health) | CI tests PostgreSQL and Docker over HTTP. Weekly checks verify the Pages report. Health alerts describe the original benchmark, not live traffic. |
| Local research | [Policy cards](v2/policy.json) · [RAG code](v2/infer.py) · [MLflow results](docs/runs.md) | Four locally run models produced 672 inference calls across 24 development and 60 test records. The public demo replays their saved outputs. |

The free Render service may take a moment to wake up. [GitHub Pages](https://thizisfranklin.github.io/OUTCOMEBENCH/) hosts a second copy of the dashboards. The public deployment has no customer database. A separate private workspace can save aggregate batch counts.

<details>
<summary><strong>Send a real request to the deployed API</strong></summary>

```sh
curl -sS https://outcomebench.onrender.com/api/triage \
  -H 'Content-Type: application/json' \
  -d '{"workflow":"Refund","status":"processing","ledger":"consistent","overdue":true,"investigation":false}'
```

The API returns `review` with the reason `Resolution deadline passed`. Change `overdue` to `false` to test the same evidence within the deadline.

</details>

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

## Copyright and use

Original material in this repository is © 2026 Franklin Osualaaham. All rights reserved. It is provided for viewing and evaluation. See the [copyright and usage notice](LICENSE). Third-party materials remain subject to their respective licenses and terms.

---

**Franklin Osualaaham** · Independent applied research
