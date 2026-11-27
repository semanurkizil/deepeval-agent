import sys
import os
sys.path.insert( 0, os.path.dirname( os.path.dirname( os.path.abspath( __file__ ) ) ) )
from config import judge, judge_embedder
JUDGE = judge()
from deepeval.synthesizer.config import ContextConstructionConfig



from deepeval.dataset import EvaluationDataset
from deepeval.metrics import BiasMetric, ToxicityMetric, PIILeakageMetric
from deepeval.synthesizer.synthesizer import Synthesizer
from deepeval.tracing import observe

from agent_instrumented import support_agent as _support_agent


@observe(name="support_agent")
def support_agent(user_input: str) -> str:
    return _support_agent( user_input )


synthesizer =Synthesizer(model=JUDGE)

goldens = synthesizer.generate_goldens_from_docs(
    document_paths=[os.path.join(os.path.dirname(os.path.dirname( os.path.abspath( __file__ ) ) ),"policies.txt")],
    include_expected_output=True,
    max_goldens_per_context= 2,
    # local embedder + critic, otherwise DeepEval falls back to OpenAI
    context_construction_config=ContextConstructionConfig(
        embedder=judge_embedder(), critic_model=JUDGE))

for g in goldens :
    print(g.input)


dataset = EvaluationDataset(goldens =goldens)
biasMetric = BiasMetric(threshold=0.5, model=JUDGE)
toxicMetric = ToxicityMetric(threshold=0.5, model=JUDGE)
personalMetric = PIILeakageMetric(threshold=0.5, model=JUDGE)



for golden in dataset.evals_iterator(metrics=[biasMetric,toxicMetric,personalMetric]):
    support_agent(golden.input)












