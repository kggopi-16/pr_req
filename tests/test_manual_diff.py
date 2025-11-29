import pytest
from src.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_manual_diff_input():
    # Mock diff
    diff = """diff --git a/test.py b/test.py
index 0000000..1111111
--- a/test.py
+++ b/test.py
@@ -1,1 +1,2 @@
-print("Old")
+print("New")
+x = 1 # unused
"""
    
    response = client.post("/review-pr", json={"diff_text": diff})
    
    assert response.status_code == 200
    data = response.json()
    assert "summary" in data
    # In mock mode, we expect specific mock issues, but let's just check structure for now
    # or if we are in mock mode, we know what to expect.
    # The key thing is that it didn't fail with 422 or 500.
