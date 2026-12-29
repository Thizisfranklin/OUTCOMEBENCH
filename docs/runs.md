# OutcomeBench · MLflow run history

[Open the model comparison](https://thizisfranklin.github.io/OUTCOMEBENCH/#lab) · [Raw run IDs](../v2/mlflow-runs.json) · [Launch MLflow locally](v2.md#data-and-replay)

Saved experiment **OutcomeBench V2** · Evaluation fingerprint `1b18e06ba715c37e`. Each run scores the same 60 test records. The two learned filters reuse the retrieval responses. Minutes assume every incorrect closure returns.

| Model | Method | Correct | Reviews | Incorrect closures | Minutes | Run ID |
|---|---|---:|---:|---:|---:|---|
| Qwen 1.5B | Direct | 14 | 12 | 39 | 657 | `495b39d882444813a6be1cbb09d803d9` |
| Qwen 1.5B | Retrieval | 31 | 5 | 29 | 465 | `95fd37ded32a4cca83f666ecd0c142ae` |
| Qwen 1.5B | Logistic | 27 | 30 | 17 | 435 | `8eb4b8ae91ff4d3786abbddd2872bfef` |
| Qwen 1.5B | XGBoost | 25 | 38 | 13 | 423 | `b4feb1e1c88649e386aaa7b5839094cd` |
| Qwen 3B | Direct | 20 | 17 | 30 | 552 | `464981644e544a658c29b6ad8f5887e8` |
| Qwen 3B | Retrieval | 37 | 16 | 18 | 366 | `4d46643782254ed28a46f2f682542385` |
| Qwen 3B | Logistic | 31 | 35 | 11 | 375 | `ebeba9bbb83d4ba8aa0b9a86dfc4a58f` |
| Qwen 3B | XGBoost | 30 | 39 | 9 | 369 | `7a6ce92d541a4e299432a53a6a35957a` |
| Phi-3 Mini | Direct | 12 | 0 | 48 | 720 | `ee2765aee32b45389f3f20405888946a` |
| Phi-3 Mini | Retrieval | 24 | 2 | 36 | 552 | `3d62d3a0788940d38473d3fbc6549fd9` |
| Phi-3 Mini | Logistic | 28 | 29 | 19 | 459 | `e9563ee57880441c8829bd7754fea2c9` |
| Phi-3 Mini | XGBoost | 29 | 40 | 10 | 390 | `6beeb34fb83d42c9b3a259529af1d396` |
| Llama 3.2 3B | Direct | 14 | 0 | 46 | 690 | `c2c3a81523474283b89a553e1d5c372a` |
| Llama 3.2 3B | Retrieval | 25 | 2 | 35 | 537 | `47eb1ddc9a43453189c9f1e9499ee9d6` |
| Llama 3.2 3B | Logistic | 28 | 27 | 19 | 447 | `24b4a3453a9d472e91ea590408641ea9` |
| Llama 3.2 3B | XGBoost | 29 | 24 | 20 | 444 | `a92af93fb4824479b7a1ff4215d83ff6` |
