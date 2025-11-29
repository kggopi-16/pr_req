from typing import List, Dict, Any
from src.agents import static_analysis_chain, performance_chain, security_chain
from src.models import ReviewResponse, Issue

class Orchestrator:
    def __init__(self):
        self.chains = {
            "static_analysis": static_analysis_chain,
            "performance": performance_chain,
            "security": security_chain
        }

    async def review_diff(self, files: List[Dict[str, Any]]) -> ReviewResponse:
        all_issues = []

        for file_data in files:
            filename = file_data["filename"]
            diff_chunk = file_data["raw_diff"]
            
            # Run chains in parallel (conceptually, or sequentially for simplicity first)
            # For MVP, we run sequentially per file
            
            results = {}
            for name, chain in self.chains.items():
                try:
                    # Invoke the chain
                    result = await chain.ainvoke({"diff_chunk": diff_chunk})
                    
                    # Process results
                    if "issues" in result:
                        for issue in result["issues"]:
                            # Enrich with filename
                            final_issue = Issue(
                                file=filename,
                                line=issue.get("line", 0),
                                severity=issue.get("severity", "medium"),
                                category=issue.get("category", "best_practice"),
                                comment=issue.get("comment", ""),
                                suggested_fix=issue.get("suggested_fix")
                            )
                            all_issues.append(final_issue)
                except Exception as e:
                    print(f"Error running chain {name} on {filename}: {e}")
                    # Continue to next chain/file even if one fails

        summary = f"Found {len(all_issues)} issues across {len(files)} files."
        
        return ReviewResponse(
            summary=summary,
            issues=all_issues,
            total_issues=len(all_issues)
        )
