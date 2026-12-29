# Reproduction guide
 
For the latest ten-policy evaluation, see [operations](operations.md). The seven-policy replay below produces the original snapshot used by the combined dashboard.

Use Python 3.12 and Node 22 from the repository root. The dashboard bundles the JSON snapshot so reviewers can work offline. FastAPI serves the same snapshot for programmatic inspection. Changing a slider does not retrain the router.

```sh
python -m venv .venv
# Activate .venv first. On Windows PowerShell use .venv/Scripts/Activate.ps1
# On Linux or macOS use source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python -m research.evaluate
npm ci
node web/build.mjs
python -m uvicorn research.api:app
```

Open http://localhost:8000 and http://localhost:8000/docs. Alternatively build with `docker build -t outcomebench .` then `docker run --rm -p 127.0.0.1:8000:8000 outcomebench`. The hosted static report runs entirely in the browser. It contains no server credentials.

## Follow one decision

Open Inspect issues, select 60 and trial 1. The ledger shows two captures for one receipt. Read the expected action and compare each policy. To replay it in the API, POST the following to /api/replay.

```json
{"issue":60,"trial":0,"policy":"Qwen","direct":6,"recovery":15}
```

The issue endpoint /api/ledger/60 excludes the answer key. A wrong status closes the simulated case and generates a hypothetical return. An invalid label triggers review. The health endpoint /api/health reports frozen inference latency and flags more than 5% invalid outputs. It does not monitor live traffic.

## PostgreSQL

Set DATABASE_URL to a dedicated PostgreSQL database before running research.evaluate. It creates ob_issue, ob_decision and ob_metrics, keyed by snapshot hash. Never use a production database. Repeated identical loads skip existing keys. Query `SELECT * FROM ob_metrics ORDER BY policy,flow` to inspect denominators.

For isolated verification with sockets unavailable, initialize an empty PostgreSQL 16 data directory as a non-root user. Run `python -m research.single_user | postgres --single -D /path/to/empty-initialized-cluster postgres`. Use a fresh, stopped cluster and a single snapshot only.

## New inference run

Keep an untouched copy of results first. Install llama-cpp-python==0.3.38 separately. Download qwen2.5-0.5b-instruct-q4_k_m.gguf from the linked model repository. The runner verifies its digest. Run `python -m research.experiment /path/to/file.gguf`, then evaluate and rebuild above. The frozen regression checks target the archived run. Hardware, sampling and runtime differences can change new outputs. Inspect raw responses before updating regression expectations.

## Reviewer exercise

The Handoff trial alternates minimal and evidence-rich handoffs in shuffled case order with random starting condition. Complete all twelve and export CSV. Run `python -m research.handoffs session.csv` to recompute accuracy and median time for each arm. Results include the extra click required to fetch missing evidence. This practice task has no consent workflow or remote collection. Obtain appropriate review and consent for formal human research.

## Interview evidence

- Built a reproducible fintech routing benchmark with 600 local model calls and seven policy comparisons across 24 simulated payment records.
- Implemented PostgreSQL scoring, FastAPI case replay and a React dashboard that exposes the trade-off between erroneous closures and human review volume.

Do not describe modeled labor as realized savings. The original benchmark.py, metrics.sql and dashboard.html rebuild only the archived pilot.
