# Data card and scoring contract

All rooms are invented. No personal, customer or transaction data. Each JSONL line represents one room. The default split uses independent pseudorandom streams keyed by seed, split and case index. 240 training and 400 test borrowers each have five variants. Never split by line. The replication uses 600 fresh streams under seed 40091 and split replication. Its draft-only inputs can be recovered from the generator and logged actions.

Each room has 17 records shuffled once across all variants. Each field has an eligible signed record, an older signed record, a future signed record and a background draft. One random field also receives an update after the eligible date and by cutoff. IDs are opaque within a room. Dates are integer day indices. No maximum age. The latest eligible signed date wins. Signed dates may tie outside the admissible window. Ties for latest eligible signed record are outside the contract. Recency baselines break ties in room order.

| Variant | Update | Gold source |
|---|---|---|
| agree_draft | Same amount, draft | Original |
| agree_signed | Same amount, signed | Update |
| draft | Changed amount, draft | Original |
| signed | Changed amount, signed | Update |
| future | Changed, signed, dated cutoff + 1 | Original |

The cutoff is sampled uniformly from 50 through 90. EBITDA ranges from 20,000 to 80,000 in steps of 100. Cash ranges from 5,000 to 25,000. Limits range from 250 to 550 in steps of 25. Debt is chosen to place net leverage 0.01 to 0.60 turns above or below the original limit, with random sign. Changes are field-specific and need not reverse a label. Amounts are USD thousands. A limit of 350 means 3.50×. This fictional covenant ignores real-world adjustments.

The actor gets a cutoff and tools. Listing a field returns IDs, dates and status. Reading an ID returns its value too. The transient fault hits the first read of the updated field, irrespective of ID. Retrying works once by design. Actors never receive case IDs, variant, margin, target, labels or scores through the protocol. The Python object is a convenience interface, not a security boundary. Do not run untrusted policy code in process.

## Metrics

* Ground truth uses an independent signed, as-of maximum by field. Net = debt − cash. Slack = limit × EBITDA − 100 × net. Negative means breach. Slack is scaled by 100. The exact output contains values and refs maps, net, slack and decision.
* Strict requires exact keys, integers, read evidence with matching field and value, governing references and internally consistent arithmetic and label. Decision checks the label alone. Masked means correct label with failed audit. Retrieval counts governing IDs read per four. A model can read every ID and still cite incorrectly.
* Unsupported counts the union of unread, malformed, mismatched and non-governing citations among submitted required claims. Ungrounded excludes authority-only defects. Missing claims fail strict and are excluded from that denominator. Extraneous keys fail schema. Flags overlap. Empty denominators are blank.
* Arithmetic error checks whether complete inputs imply the submitted intermediate values and decision. Propagation counts wrong complete inputs followed by internally consistent but wrong decisions, divided by complete wrong-input episodes. This describes an observed chain. It does not prove cognitive causation.
* Calls include failed actions. Time spans acting, including ranking and tools, excluding generation, fitting, grading and log writing. CPU time is process time. Wall-clock medians and 95th percentiles are machine dependent. No monetary conversion. Token totals include reported counts only.
* Joint requires valid grounded citations on all fields in both conflicting draft and signed cases. Draft loss subtracts draft decision accuracy from agreeing-draft accuracy. Near means absolute original margin at most 20 hundredths. Pairing is by borrower. Bootstrap resamples borrower indices 4,000 times. Degenerate intervals reflect constant observed contrasts.
* For the stress study multiply cutoff and all historical dates by the factor. Keep future offsets fixed. No retraining. For replication, train one additional logistic ranker on the original training set with dates converted to distinct within-field ranks including cutoff, centered at cutoff, times 20. This changes both spacing and scale. No optimization against replication cases.

To inspect one event stream, decompress results/main/runs.jsonl.gz and select a case, policy, fault and variant. Each row includes output, response triples, durations and metric values. Replication logs omit timing. The desk can be replayed without a fitted model. Full action logs contain repeated synthetic values and are intentionally compressed.
