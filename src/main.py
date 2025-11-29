from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from pydantic import BaseModel

from src.models import PRRequest, ReviewResponse
from src.github_client import GitHubClient
from src.orchestrator import Orchestrator

app = FastAPI(title="GitHub PR Review Agent", version="0.1.0")
orchestrator = Orchestrator()
github_client = GitHubClient()

@app.get("/")
def read_root():
    return {"message": "GitHub PR Review Agent is running"}

@app.post("/review-pr", response_model=ReviewResponse)
async def review_pr(request: PRRequest):
    # 1. Fetch Diff
    diff_text = request.diff_text
    
    # Default to global client
    client = github_client
    
    if not diff_text:
        if not request.pr_url:
            return ReviewResponse(summary="Error: Either pr_url or diff_text must be provided.", issues=[], total_issues=0)
            
        # Note: For private repos, we might need to update the client with the token from request
        if request.github_token:
            client = GitHubClient(token=request.github_token)
            
        diff_text = client.fetch_pr_diff(request.pr_url)
    
    # 2. Parse Diff
    files = client.parse_diff(diff_text)
    
    # 3. Analyze with Agents
    review = await orchestrator.review_diff(files)
    
    return review

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)
