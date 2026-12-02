import os
import uuid
import warnings

warnings.filterwarnings("ignore", category=UserWarning)

from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from tools import search_tool, wiki_tool, save_tool

load_dotenv()

class ResearchResponse(BaseModel):
    topic: str
    summary: str
    sources: list[str]
    tools_used: list[str]

llm = ChatOpenAI(
    model="openai/gpt-oss-120b",
    base_url="https://api.groq.com/openai/v1",
    api_key=os.getenv("GROQ_API_KEY")
)

tools = [search_tool, wiki_tool, save_tool]

for t in tools:
    if getattr(t, "func", None) is not None:
        t.func.__globals__["uuid"] = uuid

# 1. Agent runs ONLY your real tools (no response_format tool-call conflict)
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=(
        "You are a research assistant that helps generate a research paper. "
        "Use the search and wikipedia tools to gather accurate facts, and list the sources and tools you used."
    )
)

# 2. Dedicated structured formatter using native JSON schema
structured_llm = llm.with_structured_output(ResearchResponse, method="json_schema")

query = input("What can I help you research? ")
print("\nGenerating response, please wait...\n")

try:
    raw_response = agent.invoke({"messages": [{"role": "user", "content": query}]})
    agent_notes = raw_response["messages"][-1].content

    res = structured_llm.invoke(
        f"Format the following research findings cleanly into the requested structure. "
        f"Write the summary with clear paragraphs and bullet points.\n\n{agent_notes}"
    )

    print("=" * 60)
    print(f"TOPIC: {res.topic}")
    print("=" * 60)
    print(f"\nSUMMARY:\n{res.summary}\n")
    print("-" * 60)
    print("SOURCES:")
    for src in res.sources:
        print(f"  - {src}")
    print("\nTOOLS USED:", ", ".join(res.tools_used) if res.tools_used else "None")
    print("=" * 60)
except Exception as e:
    print("Error:", e)
    
    
    
    
    
    
# import os
# from dotenv import load_dotenv
# from openai import OpenAI

# load_dotenv()

# client = OpenAI(
#     base_url="https://api.groq.com/openai/v1",
#     api_key=os.getenv("GROQ_API_KEY")
# )

# for model in client.models.list():
#     print(model.id)

