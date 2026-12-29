# TRACE
## When a correct credit decision hides invalid evidence
Testing Reliability of AI Agents in Complex Knowledge-Work Environments
### Abstract
A financial screening agent can cite a real number and still use the wrong record. We evaluate whether agents distinguish a draft from an authorized revision and reject information unavailable at the decision date. TRACE generates five matched rooms per synthetic borrower and checks each read, input, intermediate value and decision. On 400 test borrowers with healthy tools, the latest-as-of baseline returned 89.90% correct labels and passed 18.80% of full audits. A logistic document ranker passed all standard cases. Stretching historical dates while preserving the answer exposed a failure. On 600 fresh borrowers at fourfold spacing, its decisions were 92.17% correct but only 6.67% passed audit. A rank-based date representation passed all 600. The study isolates a failure of learned selection in a fixed workflow. It establishes neither general language-model reliability nor validity for lending.
### 1    Motivation
Consider an analyst who must use information available on a particular day. A later signed statement can be accurate and still be inadmissible. A draft can repeat a valid amount and conceal that the analyst chose the wrong file. A binary decision compresses both mistakes into a single apparently successful outcome whenever they leave the sign of the margin unchanged.
The question is whether a system changes its evidence when authority changes and preserves it when irrelevant date spacing changes. These two demands can conflict for a learned scorer. A ranker that favors recent observations may appear to implement a cutoff until a sufficiently old eligible record competes with a slightly future one.
### Contributions
We release a controlled generator, action-level verifier and matched evaluation of source selection. An exploratory date transformation and an independent-seed replication expose a failure that is easy to miss in final labels. The release includes a rule control and a learned mitigation that make the scope of the result testable.
> Research report  •  28 December 2026  •  AI-generated pilot, unreviewed. No individual authorship or institutional endorsement is asserted.
---
# Prior work and hypotheses
### 2    Where TRACE fits
FinQA [1] pairs financial questions with reasoning programs, supporting evaluation of numerical operations. ConvFinQA [2] carries numerical dependencies across dialogue turns. FinanceBench [3] supplies open-book questions with evidence strings. These designs motivate separate checks for arithmetic, context and sourcing. A citation that supports a number may nevertheless fail an as-of policy.
Agent benchmarks broaden the unit of evaluation. τ-bench [4] compares final database states and assesses repeat reliability in tool-mediated interactions. Westworld [6] evaluates 88 professional diligence problems in dynamic environments. ParaRecover [7] examines localization and recovery in parallel tool use. TRACE uses a much smaller sequential workflow, with a reproducible single-read failure and matched document states.
DealTrace [5] is the closest workflow comparison. It already grounds recommendations in stages and uses interventions to localize failures. FinVerify [8] already checks temporal and source fidelity and consistency of numerical claims. Neither stage attribution nor evidence checking alone is a contribution here.
### Narrow gap
The reviewed studies leave room for a paired test that requires both switching and retaining a source under controlled changes to admissibility. TRACE holds document slots fixed, crosses amount agreement with signature status, then tests invariance to order-preserving date changes. This is a targeted comparison with eight sources. It cannot establish priority over all recent work.
### 3    Questions specified before the pilot
H1. On healthy tools, latest-as-of decision accuracy declines when the updated draft changes amount. H2. Approval metadata improves the logistic selector’s probability of using all correct sources on both the draft and signed conflict. H3. One retry improves strict success under a forced transient error and increases tool calls.
The first and third hypotheses are pipeline controls. An approval-blind deterministic ranker cannot identify a status-only change when its features remain fixed. H2 therefore measures the value of access to a necessary signal. It offers limited evidence of reasoning. Date stress and the ordinal mitigation were developed after inspecting results. The protocol is versioned in the archive and was never externally registered.
---
# Experimental design
### 4    Rooms and interventions
The training sample contains 240 borrowers and 1,200 rooms. The main test contains 400 disjoint borrowers and 2,000 rooms. Each has 17 shuffled single-field records covering debt, cash, EBITDA and a leverage limit. Each field has two historical signed observations, one future signed observation and a draft. One randomly selected field also has a later update. The actor sees no condition name. IDs and order stay fixed across variants.
|Condition|Amount|Update|Governing record
|Agree draft|Unchanged|Draft|Original
|Agree signed|Unchanged|Signed|Update
|Draft|Changed|Draft|Original
|Signed|Changed|Signed|Update
|Future|Changed|Signed after cutoff|Original
Only the latest signed record on or before cutoff is admissible. Monetary values are integer USD thousands. Limits represent hundredths of a turn. Net debt N equals debt less cash. Scaled slack S equals limit × EBITDA − 100 × N. Negative slack means breach. At zero, the borrower clears. The baseline margin is randomly signed and one to sixty hundredths of a turn from the threshold. The data card specifies ranges and sampling.
### 5    Policies and environment
The local policy lists four fields, chooses one record per field and reads each. A deterministic calculator returns the values, IDs, net debt, slack and label. In half the runs the first read of the updated field fails once. The default retries once. The ablation makes no retry and returns partial evidence. This design evaluates bounded tool use with a fixed plan.
Latest ranks by date after excluding the future. Rule additionally requires approval. Supervised models learn whether a training record governs its field from 20,400 record presentations, including repeated records. Logistic regression and a 64-tree random forest receive signed age in units of 20 days, absolute age, a future indicator and signed status. A second logistic fit omits status. Scores are pointwise probabilities, maximized within each field with room order breaking ties. The retry ablation reuses the logistic fit. No test key enters ranking.
---
# Outcomes and uncertainty
### 6    Verification
The verifier independently recomputes authoritative inputs. It checks exact field and ID, successful prior read, exact integer value, arithmetic, schema and final decision. A complete audit requires every check. Retrieval is governing records read divided by four. Unsupported claims use a missing, inconsistent or inadmissible citation among submitted amounts. Missing amounts fail completion. A source can be textually grounded but inadmissible.
For each borrower the joint endpoint is one if all four source claims pass in both conflicting draft and signed rooms. Paired contrasts average differences across borrowers. We resample 400 borrowers with replacement 4,000 times and report percentile intervals. Repeated variants are dependent. Intervals quantify generator sampling only, conditional on the training fit. They omit model fitting variability and domain shift. Constant contrasts give uninformative zero-width bootstrap intervals.
### 7    Main results
!audit
> Figure 1. Healthy tools, 2,000 episodes per policy. The retry ablation matches logistic on this slice. Percentages in the plot are rounded to one decimal.
Latest passed 376 audits but got 1,798 labels right. The difference, 1,422 cases, is the precise cost of relying on the label as a proxy for trace validity. The forest passed 1,442 audits and got 1,911 labels right. The logistic and rule policies passed all 2,000. An identical aggregate score for the reduced logistic and latest policies suggests that date information alone recovers the recency heuristic in this distribution.
---
# Where failures enter
### 8    Conflict, propagation and recovery
H1. Latest fell from 382/400 correct labels on agreeing drafts to 281/400 on conflicting drafts. The paired loss was 25.25 percentage points (95% bootstrap interval 20.50 to 30.00). There were 111 losses and 10 gains. Other erroneous records can offset a change, so an individual apparent improvement need not indicate better reasoning.
H2. Joint grounded source success was 400/400 for logistic, 0/400 without status and 270/400 for forest (67.50%, interval 62.75 to 72.00). The observed approval gain was constant. The changed draft is always newer than the original. Latest cannot pass the draft source test even when it chooses a different, still newer background draft.
H3. All local policies attempted the affected read. With a forced fault, logistic passed 2,000/2,000 with retry and 0/2,000 without. Calls rose from eight to nine. Recovery follows from the one-shot failure model. Persistent outages, ambiguous responses and realistic delays were never simulated.
|Healthy tools|Retrieval|Unsupported|Wrong inputs|Propagated
|Latest|67.11%|32.89%|1,490|202
|Forest|92.15%|7.85%|542|89
|Logistic|100%|0%|0|0
|Rule|100%|0%|0|0
> Table 1. Each row contains 2,000 episodes and 8,000 claims. Last two columns count episodes. Every incorrect citation here points to a real read. The defect is authority.
Among wrong-input episodes, 13.56% for latest and 16.42% for forest led to wrong labels under consistent arithmetic. On conflicting drafts, latest failed 57/133 decisions close to the threshold (within 0.20 turns) and 62/267 farther away. This descriptive split also reflects perturbation size and direction. The calculator produced zero observed consistency failures on complete inputs, an expected consequence of delegating arithmetic to code.
### Computation
The main run took 19.71 seconds including about 0.62 seconds of fitting on Linux x86-64. Median acting times for latest, forest, logistic and rule were 0.017, 2.950, 0.123 and 0.020 ms. Corresponding mean process CPU times were 0.025, 3.354, 0.171 and 0.028 ms. Fixed execution order and timer noise preclude fine speed claims. No inference fees were incurred.
---
# The date-spacing test
### 9    Exploratory intervention and replication
For conflicting drafts, multiply cutoff and each historical day by the same factor. Future dates retain their original distance after cutoff. The transformation preserves every eligible ordering, amount and correct ID. The original 400-case logistic audit score fell from 100% to 99.5%, 4% and 0% at factors 1, 2, 4 and 8. Forest fell from 71.5% to 6.75%, 1.75% and 0.75%. Rule stayed at 100%. A continuous age penalty can dominate the finite penalty for a future observation.
We refit logistic on the same training set after replacing each date with its rank among distinct dates in its field, including cutoff. Subtract the cutoff rank and multiply by 20 before computing features. This removes gaps while preserving ties. We evaluated both fits on 600 new synthetic borrowers (seed 40091), without retuning. At fourfold spacing 537/600 raw-age reports used at least one future record.
!spacing
> Figure 2. Paired replication. At 4×, 553/600 raw-age decisions were correct, 40 passed audit and 600 passed with ordinal dates. Audit gain 93.33 points (95% paired interval 91.17 to 95.33).
### A reproducible false clearance
Main stress case test-0001 at 4× has cutoff day 280. The model used signed debt dated 292 and a signed limit dated 290, plus two drafts dated 268. It reported net debt 150,868 and slack +2,383,751. Authorized net debt was 182,495 and slack −1,299,500. Each calculation is internally consistent. The incorrect clearance arose at selection.
---
# Interpretation and boundaries
### 10    What the replication supports
Absolute age is a useful shortcut under the training distribution. Once historical gaps grow, a learned score can prefer a future filing or draft. Ranking dates discards exactly the nuisance variation introduced by this test. The transformation is invariant by construction. The perfect empirical level also depends on learning the correct ordering on these rooms. A hard admissibility filter is simpler when the rule is known.
Ordinal preprocessing changes the scale and geometry of features as well as removing gaps. The experiment does not distinguish scale, regularization and information effects. A next comparison should include standardized age, hard filtering, rank plus age, and rules with expiry windows where elapsed days are essential. An order-only model should fail some of those cases.
### 11    Limitations
The first generator placed most background drafts after the signed record. Latest passed only 2 of 2,000 healthy audits. After inspecting an initial subset we broadened draft dates and changed the seed from 731 to 9817. The archive preserves the pilot separately. This redesign and post-hoc stress selection limit confirmatory interpretation.
All borrowers share one fictional covenant and structured metadata. Test and training streams differ but share a generator. Repeated records reduce effective diversity. Management judgment, missing evidence, document parsing, interactions with people and long-horizon planning are absent. The fixed calculator hides arithmetic difficulty. Correct labels can mask errors because generated amounts often leave the decision unchanged. No human reviewers established realism or acceptable alternative citations.
### 12    Proposed next study
Commission blinded review of paired filing excerpts and explicit authority policies. Compare chat agents with and without an evidence ledger, matched for tool budget. Test abstention when no eligible record exists. Freeze a held-out issuer split and estimate paired effects with repeated runs nested within issuer. Include expiry windows and backdated revisions as negative controls. None of these language-model or expert studies has been run.
### Availability
The accompanying repository contains the generator, split data, action logs, verifier, protocol amendment and scripts. The external adapter has mock tests only. All results above are local. The report and code were generated by an AI assistant in response to an applicant’s brief. The applicant’s independent contribution requires separate evidence.
