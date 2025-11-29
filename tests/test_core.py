import pytest
from src.github_client import GitHubClient
from src.orchestrator import Orchestrator
from unittest.mock import AsyncMock, MagicMock, patch

# Sample Diff
SAMPLE_DIFF = """diff --git a/src/main.py b/src/main.py
index 83c5a9e..5a3b2c1 100644
--- a/src/main.py
+++ b/src/main.py
@@ -1,5 +1,6 @@
 def hello():
-    print("Hello")
+    print("Hello World")
+    x = 1  # unused
"""

def test_parse_diff():
    client = GitHubClient()
    files = client.parse_diff(SAMPLE_DIFF)
    
    assert len(files) == 1
    assert files[0]["filename"] == "src/main.py"
    assert "print(\"Hello World\")" in files[0]["raw_diff"]

@pytest.mark.asyncio
async def test_orchestrator():
    # Mock the chains to avoid calling OpenAI
    mock_chain = MagicMock()
    mock_chain.ainvoke = AsyncMock(return_value={
        "issues": [
            {
                "line": 2,
                "severity": "low",
                "category": "style",
                "comment": "Unused variable",
                "suggested_fix": "Remove x"
            }
        ]
    })
    
    with patch("src.orchestrator.static_analysis_chain", mock_chain), \
         patch("src.orchestrator.performance_chain", mock_chain), \
         patch("src.orchestrator.security_chain", mock_chain):
        
        orchestrator = Orchestrator()
        # Re-inject mocks because Orchestrator init might have already captured the real chains
        orchestrator.chains = {
            "static_analysis": mock_chain,
            "performance": mock_chain,
            "security": mock_chain
        }
        
        files = [{"filename": "test.py", "raw_diff": "..."}]
        response = await orchestrator.review_diff(files)
        
        assert response.total_issues == 3 # 1 issue per chain * 3 chains
        assert response.issues[0].file == "test.py"
        assert response.issues[0].comment == "Unused variable"
