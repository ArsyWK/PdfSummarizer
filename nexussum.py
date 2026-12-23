from pypdf import PdfReader
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph,END,START
from langchain_openai import ChatOpenAI
from typing import TypedDict
from langchain.messages import HumanMessage,SystemMessage
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, pipeline
import pathlib
from openai import OpenAI


MODEL_NAME = "qwen-instruct"
# ServerLLM
client = ChatOpenAI(
    base_url="http://100.90.50.117:8005/v1",
    api_key="none",
    model=MODEL_NAME,
    extra_body={"truncate_prompt_tokens": 7000},
)


# client = ChatOllama(model='llama3.2',temperature=0)


book:str

# Output =pathlib.Path("Nexussum_Summary/NexussumharryPotter.txt")

#endregion

# region LLM

class automation(TypedDict):
    raw_text: str
    preprocessed_text: str
    summary_draft: str
    iterative_compression: str
    iteration:int

THETA = 1300
MAX_ITERS = 10

# region Nexussum
def preprocessing(state:automation)-> dict:
    text_content = state["raw_text"]
    system_prompt = SystemMessage(
        content="""you are an expert script-to-narrative converter. Transform input script into engaging prose narratives
while preserving the essence of the original work.""")
    human_prompt = HumanMessage(content=f"""
{text_content}
1. Convert dialogue to reported speech, including emotions and speaker traits.
2. Integrate narration and stage directions seamlessly.
3. Preserve original structure, pacing, and character voices.
4. Capture emotional tone and subtext.
5. Use varied language for different speaking styles.
6. Include relevant context from stage directions.
7. Create a cohesive narrative retaining key dramatic elements.
8. Maintain original language and formal written style.
9. Use third-person perspective.""")
    response = client.invoke([system_prompt, human_prompt])
    return {"preprocessed_text": response.content}

def iterative_compression(state:automation)-> dict:
    prev_sum = state["iterative_compression"]

    system_prompt = SystemMessage(content="You are an expert storyteller. Create a concise meta summary of the given previous summar")

    human_prompt = HumanMessage(
        content=f"""f
{prev_sum}
- Write a meta summary of the PREVIOUS_SUMMARY.
- Focus on key events, character traits, and interactions.
[Your meta summary here]"""
    )
    response = client.invoke([system_prompt, human_prompt])

    return {"iterative_compression": response.content,
            "iteration": state["iteration"] + 1}

def should_continue(state):
    n_words = len(state["iterative_compression"].split())
    if n_words > THETA and state["iteration"] < MAX_ITERS:
        return "again"
    return "done"

def summarizing(state:dict)-> dict:
    preprocs = state["preprocessed_text"]
    system_prompt = SystemMessage(content="You are an expert storyteller. Create a concise summary of the given part of the script.")
    human_prompt = HumanMessage(
        content=f"""
{preprocs}
- Write a summary of the PART_OF_SCRIPT.
- Focus on key events, character traits, and interactions.
[Your summary here]""")
    response = client.invoke([system_prompt, human_prompt])
    return {"summary_draft": response.content,
            "iterative_compression": response.content,  # start the loop from S0
            "iteration": 0}
# endregion



# region Node Graph
agent_builder= StateGraph(automation)

agent_builder.add_node('preprocess',preprocessing)
agent_builder.add_node('summarizing',summarizing)
agent_builder.add_node('iterative_compression',iterative_compression)

agent_builder.add_edge(START, "preprocess")
agent_builder.add_edge("preprocess", "summarizing")
agent_builder.add_conditional_edges(
    "summarizing", should_continue, {"again": "iterative_compression", "done": END})
agent_builder.add_conditional_edges(
    "iterative_compression", should_continue, {"again": "iterative_compression", "done": END})

llm = agent_builder.compile()




  # this is S_n

# with open(Output, "a", encoding="utf-8") as op:
#     # op.write(pre)
#     # op.write(sum)
#     op.write(final_summary)
# endregion














