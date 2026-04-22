from langchain import PromptTemplate, LLMChain
from langchain.chains import SimpleSequentialChain, SequentialChain

# 1. Simple sequential flow
extract_prompt = PromptTemplate(
    input_variables=["text"],
    template="Extract key facts from: {text}"
)

summarize_prompt = PromptTemplate(
    input_variables=["facts"],
    template="Write a summary using these facts: {facts}"
)

# Rule 6: LLMChain references
extract_chain = LLMChain(prompt=extract_prompt, llm=None)
summarize_chain = LLMChain(prompt=summarize_prompt, llm=None)

# Rule 2: SimpleSequentialChain ordering
overall_chain = SimpleSequentialChain(chains=[extract_chain, summarize_chain])

# 3. More prompts for Rule 1/4 (Variable flow)
classify_prompt = PromptTemplate.from_template("Classify intent: {question}")
# classify_output will be used by logic below

# 4. Implicit branching
format_prompt = PromptTemplate(
    input_variables=["results"],
    template="""
    If the results are technical, use code blocks.
    Otherwise, use plain text.
    Results: {results}
    """
)

# 5. Dead code
dead_prompt = PromptTemplate.from_template("I am never used.")

# 6. Load bearing (3+ downstream)
base_prompt = PromptTemplate.from_template("Base context: {topic}")
ext_1 = LLMChain(prompt=base_prompt)
ext_2 = LLMChain(prompt=base_prompt)
ext_3 = LLMChain(prompt=base_prompt)
# base_prompt has 3 outgoing edges to chains

# 7-12: Fillers to reach 12 prompts
p7 = PromptTemplate.from_template("P7: {var}")
p8 = PromptTemplate.from_template("P8: {var}")
p9 = PromptTemplate.from_template("P9: {var}")
p10 = PromptTemplate.from_template("P10: {var}")
p11 = PromptTemplate.from_template("P11: {var}")
p12 = PromptTemplate.from_template("P12: {var}")
