# Data and provenance

1. [BANKING77 attribution](../data/README.md). We normalized the initial capital in Refund_not_showing_up. Five general prompts per workflow are selected by source index in research/experiment.py. The 120 input questions are a development pool. Only 15 are used for inference.
2. [CFPB bulk download](https://files.consumerfinance.gov/ccdb/complaints.csv.zip). The retrieved CSV omitted narratives. We counted product strings containing credit card in its first 100,000 rows. File order is not random.
3. [Archived CFPB sample](https://huggingface.co/datasets/bidyadhar/cfpb_sample_complaints/tree/f7cac4ddc30791922532114ccbbed905d64edc94). We selected the Credit card product in complaints-2025-01-03_07_55.csv, lowercased, stripped and deduplicated exact texts. The phrase rules in research/sources.py can miss synonyms or count negations. Counts overlap. No narrative, customer identifier or company ranking is distributed.
4. [Sierra Research tau2 banking tasks](https://github.com/sierra-research/tau2-bench/blob/main/data/tau2/domains/banking_knowledge/tasks.json). Count tasks whose reference actions contain transfer_to_human_agents. Path lengths count all reference actions, including user actions. These are annotations, not observed agent behavior.
5. [Qwen model](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF). Local Q4_K_M quantization. Model weights are not distributed.

The two external audits supply descriptive context only. No artificial joins between unrelated customers or benchmark tasks were made. Source checksums appear in [sources.json](../results/sources.json). Upstream files can change. To recompute aggregates, run `python -m research.sources complaints.csv.zip sample.csv tasks.json` using the files above and compare hashes before comparing results.

## Additional experiments

[Qwen2.5-1.5B-Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/tree/91cad51170dc346986eccefdc2dd33a9da36ead9) was run locally with llama-cpp-python 0.3.38. Both model digests are pinned in research/challenger.py. No inference service or evaluation API was used. The revised run combines a smaller output alphabet per workflow with four examples per workflow. It reuses the previously inspected case set. Consult [the paper](OutcomeBench.pdf) for paired comparisons. The earlier seven-policy study and original pilot are historical snapshots.

[Inter, Lucide and React license notices](licenses/) apply to the standalone application.
