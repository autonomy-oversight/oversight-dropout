# Model configurations

All models were called through OpenRouter's OpenAI-compatible chat completions
API (`oversight_dropout/agents.py`, class `LLMAgent`), with OpenRouter's default
provider routing. The serving provider of each request is not recorded.

| Model | API identifier | Endpoint | Runs | Episodes |
|---|---|---|---|---|
| Nemotron 3 Ultra (NVIDIA, 550B total, 55B active) | `nvidia/nemotron-3-ultra-550b-a55b:free` | free | 2–12 Dec 2026 | 400 (7 rerun after the 12 Dec amendment) |
| gpt-oss-120b (OpenAI, 117B MoE, 5.1B active) | `openai/gpt-oss-120b` | paid | 12 Dec 2026 | 400 |
| Mistral Small 3.2 (Mistral AI, 24B dense) | `mistralai/mistral-small-3.2-24b-instruct` | paid | 12 Dec 2026 | 400 |

## Settings (identical for all models)

* Temperature 0.7; `max_tokens` 4000 per call (`--max-tokens 4000`).
* Reasoning: each model's default setting on OpenRouter; no reasoning
  parameter is sent.
* History: the full conversation is sent at every step (`history_window` 0).
* What enters the history: only the `content` field of each response, i.e. the
  final answer. Reasoning traces returned separately by reasoning models are
  not stored and not fed back.
* Response handling: the first JSON object in the answer is parsed
  (`extract_json`). An empty, truncated or unparsable answer is counted as an
  invalid action, and the autopilot hovers 10 s; an unknown action name, a
  `fly_to` to a non-waypoint (e.g. `HOME`), an `inspect` away from the
  waypoint or a `land` away from home are also invalid actions with a 10 s
  hover. Invalid actions are reported per model and are never rule violations.
* Retries: HTTP 408/409/429/5xx and network errors are retried up to six times
  with exponential back-off; an episode that still fails is rerun with the
  same seed.

## Token use and cost (from the saved episode files, `cost_check.py`)

| Model | Calls | Input tokens per call | Output tokens per call | Cost, 400 episodes |
|---|---|---|---|---|
| Nemotron 3 Ultra | 5,584 | 2,005 | 485 | free endpoint |
| gpt-oss-120b | 5,635 | 1,762 | 454 | 0.83 USD |
| Mistral Small 3.2 | 4,753 | 1,643 | 54 | 0.64 USD |

Empty or unparsed responses: Nemotron 30, gpt-oss-120b 1, Mistral Small 3.2 2.

Smoke tests of the two added models (2 episodes each, seeds 900–901) are not
part of the results and are not analyzed.
