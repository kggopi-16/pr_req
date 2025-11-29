from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List, Literal, Optional
import os

# Define output models for LangChain parsers (mirroring src/models.py but for internal chain use)
class AgentIssue(BaseModel):
    line: int = Field(description="Line number of the issue")
    severity: Literal["low", "medium", "high", "critical"] = Field(description="Severity of the issue")
    category: Literal["logic", "security", "performance", "style", "best_practice"] = Field(description="Category of the issue")
    comment: str = Field(description="Description of the issue")
    suggested_fix: Optional[str] = Field(description="Suggested fix for the issue")

class AgentAnalysis(BaseModel):
    issues: List[AgentIssue] = Field(description="List of issues found")

# Initialize LLM only if not in mock mode
# llm = ChatOpenAI(model="gpt-4-turbo-preview", temperature=0)

# --- Prompts ---

static_analysis_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a Static Analysis Agent. Analyze the code diff for logic errors, readability issues, unused variables, missing error handling, and general code smells. Return a JSON object with a list of issues."),
    ("user", "Analyze this diff:\n\n{diff_chunk}")
])

performance_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a Performance Optimization Agent. Analyze the code diff for nested loops, expensive operations, and N+1 query risks. Return a JSON object with a list of issues."),
    ("user", "Analyze this diff:\n\n{diff_chunk}")
])

security_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a Security Agent. Analyze the code diff for XSS, SQL injection, hardcoded secrets, and unsafe dependencies. Return a JSON object with a list of issues."),
    ("user", "Analyze this diff:\n\n{diff_chunk}")
])

# --- Chains ---

MOCK_MODE = os.getenv("MOCK_MODE", "false").lower() == "true"

if MOCK_MODE:
    from langchain_core.runnables import RunnableLambda
    
    def mock_analysis(input_data):
        return {
            "issues": [
                {
                    "line": 10,
                    "severity": "medium",
                    "category": "style",
                    "comment": "This is a MOCK issue. Real analysis requires OpenAI API key.",
                    "suggested_fix": "Add API key to .env"
                }
            ]
        }
    
    # Create mock chains that return the same structure
    static_analysis_chain = RunnableLambda(mock_analysis)
    performance_chain = RunnableLambda(mock_analysis)
    security_chain = RunnableLambda(mock_analysis)
else:
    llm = ChatOpenAI(model="gpt-4-turbo-preview", temperature=0)
    parser = JsonOutputParser(pydantic_object=AgentAnalysis)
    static_analysis_chain = static_analysis_prompt | llm | parser
    performance_chain = performance_prompt | llm | parser
    security_chain = security_prompt | llm | parser
