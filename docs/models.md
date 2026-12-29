# Optional language-model experiment • unexecuted

The standard run trains local classifiers. No chat endpoint was used for the reported results. The adapter accepts a trusted OpenAI-compatible chat completions URL, including a self-hosted open-weight model server. It expects non-streaming text, temperature zero and max_tokens support. It does not download weights or require a vendor SDK. Example for an already running local server with the alias local-model:

```bash
export TRACE_URL=http://127.0.0.1:8000/v1/chat/completions
python -m tracebench.run --model local-model --limit 1 --data scratch/chat-data --out scratch/chat
python -m tracebench.report scratch/chat
python -m tracebench.audit scratch/chat scratch/chat-data
```

For hosted inference set TRACE_URL to the full trusted HTTPS endpoint, supply TRACE_KEY through a secret manager and replace the model alias with a supported model ID. Clear TRACE_KEY when switching servers. Never commit credentials. Each case runs ten episodes with at most 16 completions each, up to 600 output tokens per turn. Context grows with the trajectory. Even a one-case run may incur fees. Inspect the prompt and cost ceiling first.

Chat receives a fresh context and no demonstrations. It selects its own actions and computes its own answer. No calculator or file access is provided. The protocol differs from the deterministic arithmetic baseline. Malformed actions consume turns. Transport failures are recorded and score as incomplete. Exclude infrastructure outages from capability comparisons by rerunning complete blocks and reporting outage rates separately. Verify chat.usage_complete before costing. Record endpoint version, model revision, prices, date and deployment externally. Restrict logs to synthetic data. A mock tests the loop, malformed replies and timeouts. Compatibility with live servers remains unverified.

Future evaluation should randomize order, fix budgets, use fresh contexts, repeat each block three times and cluster by borrower. Report action, extraction, citation and arithmetic failures separately. Add the identical calculator to both configurations before attributing differences to model quality.
