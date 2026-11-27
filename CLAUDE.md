# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Teaching repo for a university course on AI test automation with DeepEval. Students run everything locally on **Ollama** — no API keys. Student-facing setup guide (Turkish): `KURULUM.md`.

## Setup

```bash
ollama pull llama3.2 && ollama pull nomic-embed-text
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
# or: python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

`.env` is optional; see `.env.example` for `AGENT_MODEL`, `JUDGE_MODEL`, `EMBED_MODEL`, `OLLAMA_BASE_URL`.

## Running

Run from the repo root.

```bash
python agent_plain.py / agent_instrumented.py / rag_agent.py / chatbot.py   # sanity checks
python evals/test_TaskCompletion.py          # TaskCompletion on a plain LLMTestCase
python evals/test_TracingComponentsTest.py   # TaskCompletion + ToolCorrectness (goldens w/ expected_tools)
python evals/test_multipleEvalsTest.py       # AnswerRelevancy + PromptAlignment + StepEfficiency
python evals/test_customMetricEvals.py       # GEval correctness vs expected_output
python evals/test_rag_agent.py               # ContextualPrecision/Recall + AnswerRelevancy + Faithfulness
python evals/test_chatbot.py                 # TurnRelevancy + KnowledgeRetention + ConversationCompleteness
python evals/test_chatbot_customreqd.py      # ConversationalGEval incl. TOOLS_CALLED
python evals/test_agent_synthesized.py       # Synthesizer goldens from policies.txt + Bias/Toxicity/PII (slowest)
```

Eval files are plain scripts (`evaluate()` / `evals_iterator()`), not pytest; a failing metric does not change the exit code.

## Architecture

- **`config.py`** is the single source of model configuration. Agents use `agent_llm()` / `agent_embeddings()` (langchain-ollama); every DeepEval metric gets `model=JUDGE` where `JUDGE = judge()` (`deepeval.models.OllamaModel`). The Synthesizer additionally needs `ContextConstructionConfig(embedder=judge_embedder(), critic_model=JUDGE)` or it silently falls back to OpenAI. Never hard-code `model="gpt-4o"` or omit `model=` on a metric — that also falls back to OpenAI.
- `chatbot.py` uses the OpenAI SDK pointed at Ollama's OpenAI-compatible endpoint (`{OLLAMA_BASE_URL}/v1`), managing its own tool loop.
- `agent_instrumented.py` loads one extra tool from `mcp_server.py` over stdio (spawned with `sys.executable`).
- Instrumentation pattern: `CallbackHandler()` passed via `config={"callbacks": [...]}`; eval files wrap the agent in `@observe` and copy `expected_tools` / `expected_output` from `get_current_golden()` into `update_current_trace(...)` — DeepEval 4.0.4 reads these from the trace, not the golden. `rag_agent.py` forwards retrieved chunks as `retrieval_context`.
- Eval files insert the repo root into `sys.path` before importing `config` / agents.

## Known issues / patches

- **deepeval 4.0.4 + sentry-sdk 3.x** crashes on import (`Unknown option 'profiles_sample_rate'`) → `sentry-sdk<3` pinned in requirements.
- **`_make_hashable` bug** (unhashable `ToolMessage` in tool output crashes `ToolCorrectnessMetric`) → monkeypatched at import time in `config.py`; no edits to site-packages.
- **Data mismatch (intentional? unresolved):** `policies.txt` and `mcp_server.py` say Express = $12.99 / Standard 3–5 days; `rag_agent.py` POLICY_DOCS say $15 / 5–7 days. `test_rag_agent.py` goldens match `rag_agent.py`.
- **StepEfficiencyMetric** doesn't clamp the judge's score; small judges sometimes reply on a 0–10 scale (seen: average 2.17) → clamped to [0, 1] in `config.py`.
- Synthesizer needs `chromadb`, `langchain-community`, `langchain-text-splitters`, `tiktoken` (all in requirements).
- Small judge (`llama3.2`, 3B) gives unreliable scores (copies few-shot examples into reasons, e.g. "visual details"). Measured on 2026-11-26: TaskCompletion 0.50→0.95, Faithfulness 0.17→1.00, PromptAlignment 0.00→0.67 when switching the judge to `qwen2.5:7b`.
