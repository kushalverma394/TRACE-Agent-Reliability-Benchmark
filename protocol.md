# Design record before runs

A within-case test of selective updating. Fix the borrower, cutoff, document slots and all but one amount. Cross agreement vs disagreement with draft vs signed status on a later record. Also move signed conflicts beyond the cutoff. Audit exact source selection even when amounts agree. Repeat under a single transient read fault. Independent unit = underlying deal, never the variant.

H1. Latest-as-of selection will lose decision accuracy on conflicting drafts relative to agreeing drafts. This positive control depends mechanically on crossing frequency.
H2. A learned reranker trained with approval and date metadata will improve joint source selection across conflicting draft/signed pairs relative to removing approval. Primary contrast = logistic minus reduced logistic, paired bootstrap by deal, healthy tools.
H3. Retry will improve strict completion under faults with greater call cost, conditional on querying the affected record. Report unconditional paired effect too.
Exploratory: quantify decisions that mask defective provenance, and condition propagation on threshold distance. A symbolic policy implementation checks solvability. Equal document counts control context size. Shared generator structure, arithmetic delegated to code, selection shortcuts and deliberately placed faults limit external validity. No external registration or untouched confirmatory corpus.

## Amendment after exploratory inspection

The initial generator placed one background draft per field between day minus four and cutoff. This nearly eliminated clean strict successes for the recency control (2 of the first 920 healthy episodes). The main generator samples background drafts from day one to cutoff. This changes later RNG draws. We retain the pilot code and log, use a different seed (9817) for the main run and label all inferences exploratory. No model hyperparameter search. Pilot seed 731. Recreate pilot by substituting its source and seed in a separate copy. Do not pool the runs.
