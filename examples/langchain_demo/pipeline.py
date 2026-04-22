from langchain import PromptTemplate, LLMChain
from langchain.chains import SimpleSequentialChain

EXTRACT_ENTITIES_PROMPT = PromptTemplate(
    input_variables=["text"],
    template="Extract all named entities (people, places, organizations) from this text: {text}"
)

SUMMARIZE_PROMPT = PromptTemplate(
    input_variables=["entities", "text"],
    template="Summarize the following document using the identified entities as focal points: Entities: {entities}\\nText: {text}"
)

CLASSIFY_INTENT_PROMPT = PromptTemplate(
    input_variables=["question"],
    template="Classify the intent of the user question into CATEGORIES: technical, general, or billing. Question: {question}"
)

ANSWER_TECHNICAL_PROMPT = PromptTemplate(
    input_variables=["question", "context"],
    template="You are a senior engineer. Answer this technical question: {question}\\nContext: {context}"
)

ANSWER_GENERAL_PROMPT = PromptTemplate(
    input_variables=["question", "context"],
    template="You are a friendly assistant. Answer this question: {question}\\nContext: {context}"
)

# Load-bearing: many things depend on RERANK_PROMPT
RERANK_PROMPT = PromptTemplate(
    input_variables=["chunks", "query"],
    template="Rerank these chunks by relevance to the query: {query}\\nChunks: {chunks}"
)

# Has implicit branch
FORMAT_RESPONSE_PROMPT = PromptTemplate(
    input_variables=["answer", "intent"],
    template="""
    Format the final answer for the user.
    If the intent was technical, use code blocks and technical terminology.
    If the intent was general, use plain prose and simple analogies.
    
    Answer: {answer}
    """
)

# Chains
extract_chain = LLMChain(prompt=EXTRACT_ENTITIES_PROMPT)
summary_chain = LLMChain(prompt=SUMMARIZE_PROMPT)
doc_pipeline = SimpleSequentialChain(chains=[extract_chain, summary_chain])
