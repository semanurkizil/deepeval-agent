# DeepEval Agentic Testing Demo

A minimal teaching repo that shows how to evaluate a LangChain agent with
DeepEval's component-level evaluation: **Task Completion** and **Tool
Correctness** metrics. Everything runs **locally and for free on Ollama**
— no API keys needed. Models are configured in `config.py` / `.env`.

> 🇹🇷 **Öğrenciler:** kurulum ve çalıştırma adımları için [KURULUM.md](KURULUM.md) dosyasına bakın.

---

## Files in this repo

| File | Who writes it (in real life) | What it does |
|---|---|---|
| `config.py` | — | Model settings (Ollama agent, judge, embeddings). |
| `agent_plain.py` | Developer (before evals exist) | A normal LangChain agent. No DeepEval code anywhere. |
| `agent_instrumented.py` | Developer (after QA asks) | The **same** agent, made observable to DeepEval (+ one MCP tool). |
| `rag_agent.py` / `chatbot.py` | Developer | RAG agent and multi-turn chatbot. |
| `evals/test_*.py` | QA / Tester (you) | Import the agents, define goldens, run metrics. |

---

## The teaching point

The diff between `agent_plain.py` and `agent_instrumented.py` is **4 lines**.
That's the entire ask QA makes of dev:

1. `from deepeval.integrations.langchain import CallbackHandler`
2. `deepeval_callback = CallbackHandler()`
3. `config={"callbacks": [deepeval_callback]}` on `.invoke()`
4. `@observe(name="support_agent")` on the outer wrapper function

Everything else stays exactly the same.

Show students both files side by side. Once they see the diff is tiny,
they stop being intimidated by component-level evaluation.

---

## How to run

```bash
# 1. Install Ollama (https://ollama.com) and pull the models
ollama pull llama3.2
ollama pull nomic-embed-text

# 2. Install dependencies
pip install -r requirements.txt

# 3. Sanity check: run the agent on its own
python agent_instrumented.py

# 4. Run an evaluation
python evals/test_TracingComponentsTest.py
```

---

## What you'll see when you run `evals/test_TracingComponentsTest.py`

DeepEval will:
1. Invoke `support_agent(...)` for each golden input
2. Capture the full trace (LangChain LLM call + tool call + final message)
3. Apply **Task Completion** to the whole trace
4. Apply **Tool Correctness** to the tool-call span
5. Print scores + reasons per golden

The third golden is intentionally borderline — watch for the interesting
case where Task Completion may pass but Tool Correctness fails (or vice
versa). That's the moment that makes component-level evaluation click.

---

## Suggested lesson flow

| Minute | Activity |
|---|---|
| 0–5 | Show `agent_plain.py`. Ask: "How would you test this?" |
| 5–10 | Show `agent_instrumented.py` side-by-side. Walk through the 4-line diff. |
| 10–25 | Walk through `evals/test_TracingComponentsTest.py` line by line. |
| 25–35 | Run it live. Discuss the borderline result. |
| 35+ | Open discussion: what other metrics? what other goldens? |

---

## Reality checks before teaching

DeepEval's integration surface evolves. Before your first session, run the
demo end-to-end once and confirm:

- `ollama list` shows `llama3.2` and `nomic-embed-text` — the agent model
  must support tool calling.
- `from deepeval.integrations.langchain import CallbackHandler` — works as
  written in recent DeepEval versions; older versions may use a different
  import path.
- `Golden(expected_tools=[ToolCall(name="...")])` — accepted in current
  DeepEval; in older versions you may need to pass via `additional_metadata`
  and unpack via `update_current_span`.

Fix any version issue once, then it's solid for the whole course.
