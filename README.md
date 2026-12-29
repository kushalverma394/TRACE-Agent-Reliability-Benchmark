# TRACE | Testing Reliability of AI Agents in Complex Knowledge-Work Environments

**When should a financial agent revise a decision?** This synthetic benchmark tests whether a screening workflow can ignore a draft, adopt an authorized revision and exclude a future filing. Every amount has a record ID. The verifier checks what was actually read.

**Status** • Research pilot • Python 3.12 • CPU • No credentials required for local runs

![Replication across date scales](results/main/spacing.png)

On 600 fresh synthetic borrowers, stretching historical dates fourfold left every correct record unchanged. A logistic document selector still returned 553 correct decisions, but only 40 complete, correctly sourced reports. A version trained on date order passed 600. That feature preserves exactly the ordering the task requires. This experiment tests constrained retrieval and deterministic calculation. **No LLM or human expert was evaluated.**

## Reproduce

Run from this directory in Bash on Linux or macOS. The reference run used Linux x86-64 with CPython 3.12.16. Use a new destination on each run. Package installation requires a package index or cached wheels.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash reproduce.sh scratch/first
```

With dependencies already installed, only the last line is needed. The script tests, regenerates both datasets, trains models, executes three studies, redraws charts, replays actions, and compares every non-timing episode field and paired tables to the release. No download of financial records or weights. Exact floating-point or classifier ties may vary across platforms. To check the stored release alone:

```bash
python -m unittest discover -v
python -m tracebench.audit results/main data
```

## Findings

Healthy tools, 400 borrowers × 5 variants per configuration. Decisions require only a correct label. Full audits require every input, ID, intermediate and decision. Retrieval is the share of four authoritative records actually read.

| Selector | Decision | Full audit | Retrieval | Median ms |
|---|---:|---:|---:|---:|
| Latest by cutoff |89.90%|18.80%|67.11%|0.017|
| Logistic without status |89.90%|18.80%|67.11%|0.165|
| Random forest |95.55%|72.10%|92.15%|2.950|
| Logistic |100%|100%|100%|0.123|
| Logistic without retry |100%|100%|100%|0.249|
| Explicit rule |100%|100%|100%|0.020|

The main study contains 24,000 episodes including forced timeouts. The exploratory date test adds 6,400, including repeat controls. The new-seed study adds 4,800. An earlier 24,000-episode pilot is archived separately. Variants and repeated policies are dependent. See [design changes](protocol.md) and [paper](docs/TRACE-Paper.pdf).

## Code and data

| Path | Purpose |
|---|---|
| tracebench/data.py, config.json | Seeded training and test rooms |
| tracebench/tools.py, policies.py | List and read operations, model fitting and workflow |
| tracebench/chat.py | Optional JSON action loop, local or hosted |
| tracebench/grade.py, audit.py | Gold construction, failure flags, replay |
| tracebench/run.py, report.py | Execution, compressed logs, paired bootstrap |
| tracebench/stress.py, replicate.py, figures.py | Date tests, ordinal transformation and plots |
| results/main | Manifest, trace logs, CSV tables and figures |
| results/pilot | Earlier generator snapshot, manifest, summaries and traces |
| docs | Research documents, data card, architecture and talk |

[Data card and metrics](docs/spec.md) · [Architecture](docs/architecture.md) · [External model protocol](docs/models.md) · [References](docs/references.md)

## Custom local experiment

```bash
python -m tracebench.run --config config.json --limit 10 --data scratch/small-data --out scratch/small
python -m tracebench.report scratch/small
python -m tracebench.audit scratch/small scratch/small-data
```

Change the seed or sizes in a copy of config.json. Use fresh output and data directories. A run regenerates the data path. Test labels remain derivable from the public generator. Treat this as a white-box diagnostic, never a secure leaderboard.

## Provenance and release

An AI assistant designed and implemented this pilot, executed the local experiments and drafted the materials from a fellowship brief. No individual authorship, independent project leadership, institutional endorsement or expert validation is claimed. Synthetic values and policy rules are for evaluation only. This review copy grants no explicit reuse license. Choose a license and confirm rights before public distribution. Application materials are separate from this repository.
