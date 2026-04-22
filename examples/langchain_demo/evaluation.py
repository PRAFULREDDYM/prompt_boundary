from langchain import PromptTemplate, LLMChain

FAITHFULNESS_EVAL_PROMPT = PromptTemplate(
    input_variables=["answer", "context"],
    template="Determine if the answer is faithful to the context. Context: {context}\\nAnswer: {answer}"
)

RELEVANCE_EVAL_PROMPT = PromptTemplate(
    input_variables=["answer", "question"],
    template="Rate the relevance of the answer (0-5) to the question: {question}\\nAnswer: {answer}"
)

# Another dead code example
DEAD_EVAL_PROMPT = PromptTemplate(
    input_variables=["input"],
    template="I analyze input but am never called."
)

# Use RERANK_PROMPT here too to make it load-bearing
from .pipeline import RERANK_PROMPT
eval_rerank = LLMChain(prompt=RERANK_PROMPT)
faithfulness_chain = LLMChain(prompt=FAITHFULNESS_EVAL_PROMPT)
relevance_chain = LLMChain(prompt=RELEVANCE_EVAL_PROMPT)
