from langchain import PromptTemplate, LLMChain

ROUTER_PROMPT = PromptTemplate(
    input_variables=["input"],
    template="Route this input to the correct tool: {input}"
)

TOOL_SELECTION_PROMPT = PromptTemplate(
    input_variables=["tools", "input"],
    template="Select the best tool from {tools} for this input: {input}"
)

# Agentic loop prompts
SCRATCHPAD_PROMPT = PromptTemplate(
    input_variables=["thought", "action", "observation"],
    template="Thought: {thought}\\nAction: {action}\\nObservation: {observation}\\nFinal Answer:"
)

OBSERVATION_PROMPT = PromptTemplate(
    input_variables=["result"],
    template="Incorporate this result into your memory: {result}"
)

FINAL_ANSWER_PROMPT = PromptTemplate(
    input_variables=["task", "history"],
    template="Based on the history of thought and actions, provide the final answer for {task}:\\n{history}"
)

ERROR_RECOVERY_PROMPT = PromptTemplate(
    input_variables=["error"],
    template="An error occurred: {error}. How should we recover?"
)

# Shared usage
from .pipeline import RERANK_PROMPT
agent_rerank = LLMChain(prompt=RERANK_PROMPT)
router_chain = LLMChain(prompt=ROUTER_PROMPT)
