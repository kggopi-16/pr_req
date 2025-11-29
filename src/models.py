from pydantic import BaseModel, Field
from typing import List, Optional, Literal

class PRRequest(BaseModel):
    pr_url: Optional[str] = Field(None, description="The URL of the GitHub Pull Request")
    diff_text: Optional[str] = Field(None, description="Manual diff input (if not using URL)")
    github_token: Optional[str] = Field(None, description="Optional GitHub token for private repos")

class Issue(BaseModel):
    file: str
    line: int
    severity: Literal["low", "medium", "high", "critical"]
    category: Literal["logic", "security", "performance", "style", "best_practice"]
    comment: str
    suggested_fix: Optional[str] = None

class ReviewResponse(BaseModel):
    summary: str
    issues: List[Issue]
    total_issues: int
