from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url
from dotenv import load_dotenv
import os

load_dotenv()

groq_api_key = os.getenv("GROQ_API_KEY")
if not groq_api_key:
    raise RuntimeError("GROQ_API_KEY is not set in the environment. Add it to .env or your shell environment.")

# ✅ Groq model
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=groq_api_key,
    temperature=0
)

# 1st agent
def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search],
        system_prompt=(
            "You are a research assistant. "
            "Use the web_search tool to find accurate and recent information. "
            "Always return real URLs. Do not hallucinate."
        )
    )

# 2nd agent
def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url],
        system_prompt=(
            "You are a content extraction agent. "
            "You MUST select a real URL from the input and call scrape_url. "
            "Do not invent URLs. Only use provided links."
        )
    )

# Writer chain
writer_prompt = ChatPromptTemplate.from_messages([
    ("system", 
     "You are an expert research writer. Write structured, factual, and detailed reports."),
    
    ("human", """Write a detailed research report.

Topic: {topic}

Research Data:
{research}

Requirements:
- Clear Introduction
- At least 3 detailed key findings
- Strong conclusion
- Include sources (URLs)

Make it professional and informative.
"""),
])

writer_chain = writer_prompt | llm | StrOutputParser()

# Critic chain
critic_prompt = ChatPromptTemplate.from_messages([
    ("system", 
     "You are a strict research critic. Be honest, analytical, and precise."),
    
    ("human", """Review the research report below.

Report:
{report}

Give:
- Score out of 10
- 2–3 strengths
- 2–3 improvements
- Final verdict
"""),
])

critic_chain = critic_prompt | llm | StrOutputParser()
