from langchain import PromptTemplate, LLMChain

QUERY_EXPANSION_PROMPT = PromptTemplate(
    input_variables=["query"],
    template="Expand this search query into 3 specific variations: {query}"
)

CHUNK_RELEVANCE_PROMPT = PromptTemplate(
    input_variables=["chunk", "query"],
    template="Score the relevance of this chunk (0-10) to the query: {query}\\nChunk: {chunk}"
)

# Dead code - defined but never used
CITATION_PROMPT = PromptTemplate(
    input_variables=["answer", "sources"],
    template="Add citations to this answer using the provided sources: {sources}\\nAnswer: {answer}"
)

# Hyde prompt
HYPOTHETICAL_DOC_PROMPT = PromptTemplate(
    input_variables=["query"],
    template="Write a hypothetical document that answers this query: {query}"
)

# Linkage (simulated via usage in chains)
from .pipeline import RERANK_PROMPT
rerank_chain = LLMChain(prompt=RERANK_PROMPT)
expansion_chain = LLMChain(prompt=QUERY_EXPANSION_PROMPT)
hyde_chain = LLMChain(prompt=HYPOTHETICAL_DOC_PROMPT)
