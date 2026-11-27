"""
config.py
=========
Single place for every model used in this repo. Everything runs locally on
Ollama, so no API keys are needed.

Override any value in .env, e.g.:
    AGENT_MODEL=qwen2.5:7b
    JUDGE_MODEL=qwen2.5:7b
"""

import os

from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
AGENT_MODEL = os.getenv("AGENT_MODEL", "llama3.2")        # must support tool calling
JUDGE_MODEL = os.getenv("JUDGE_MODEL", "llama3.2")        # bigger = more reliable scores
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")


# ---------------------------------------------------------------------------
# Agent side (LangChain)
# ---------------------------------------------------------------------------
def agent_llm():
    from langchain_ollama import ChatOllama
    return ChatOllama(model=AGENT_MODEL, base_url=OLLAMA_BASE_URL, temperature=0)


def agent_embeddings():
    from langchain_ollama import OllamaEmbeddings
    return OllamaEmbeddings(model=EMBED_MODEL, base_url=OLLAMA_BASE_URL)


# ---------------------------------------------------------------------------
# Judge side (DeepEval) — pass `judge()` as model=... to every metric
# ---------------------------------------------------------------------------
def judge():
    from deepeval.models import OllamaModel
    return OllamaModel(model=JUDGE_MODEL, base_url=OLLAMA_BASE_URL, temperature=0)


def judge_embedder():
    from deepeval.models import OllamaEmbeddingModel
    return OllamaEmbeddingModel(model=EMBED_MODEL, base_url=OLLAMA_BASE_URL)


# ---------------------------------------------------------------------------
# DeepEval 4.0.4 workaround: ToolCall.__hash__ crashes when a tool output is an
# unhashable object (e.g. a LangChain ToolMessage), which breaks
# ToolCorrectnessMetric. Fall back to str() for anything unhashable.
# ---------------------------------------------------------------------------
def _patch_deepeval_hashing():
    from deepeval.test_case import llm_test_case as _tc

    original = _tc._make_hashable

    def safe_make_hashable(obj):
        result = original(obj)
        try:
            hash(result)
            return result
        except TypeError:
            return str(obj)

    _tc._make_hashable = safe_make_hashable


_patch_deepeval_hashing()


# ---------------------------------------------------------------------------
# DeepEval 4.0.4: StepEfficiencyMetric trusts the judge's raw score. Small local
# judges sometimes answer on a 0–10 scale (e.g. 5.0), giving averages > 1.
# Clamp to [0, 1]; values > 1 are treated as a 0–10 answer.
# ---------------------------------------------------------------------------
def _patch_step_efficiency():
    from deepeval.metrics.step_efficiency.step_efficiency import StepEfficiencyMetric

    def _clamp(verdict):
        s = verdict.score
        if s > 1:
            s = s / 10 if s <= 10 else 1.0
        verdict.score = max(0.0, min(1.0, s))
        return verdict

    sync_get, async_get = StepEfficiencyMetric._get_score, StepEfficiencyMetric._a_get_score

    def _get_score(self, *a, **kw):
        return _clamp(sync_get(self, *a, **kw))

    async def _a_get_score(self, *a, **kw):
        return _clamp(await async_get(self, *a, **kw))

    StepEfficiencyMetric._get_score = _get_score
    StepEfficiencyMetric._a_get_score = _a_get_score


_patch_step_efficiency()
