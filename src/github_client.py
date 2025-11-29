import requests
import re
from typing import Dict, List, Any
import os

class GitHubClient:
    def __init__(self, token: str = None):
        self.token = token or os.getenv("GITHUB_TOKEN")
        
        # Don't use placeholder tokens
        if self.token and "placeholder" in self.token:
            self.token = None
            
        self.headers = {
            "Accept": "application/vnd.github.v3.diff",
        }
        if self.token:
            self.headers["Authorization"] = f"token {self.token}"

    def fetch_pr_diff(self, pr_url: str) -> str:
        """
        Fetches the raw diff of a Pull Request.
        Expected URL format: https://github.com/owner/repo/pull/number
        """
        # Extract API URL from PR URL
        # https://github.com/owner/repo/pull/42 -> https://api.github.com/repos/owner/repo/pulls/42
        match = re.search(r"github\.com/([^/]+)/([^/]+)/pull/(\d+)", pr_url)
        if not match:
            raise ValueError("Invalid GitHub PR URL")
        
        owner, repo, pr_number = match.groups()
        api_url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}"
        
        response = requests.get(api_url, headers=self.headers)
        if response.status_code != 200:
            raise Exception(f"Failed to fetch PR diff: {response.status_code} {response.text}")
        
        return response.text

    def parse_diff(self, diff_text: str) -> List[Dict[str, Any]]:
        """
        Parses a raw diff string into a structured format.
        Returns a list of file diffs.
        """
        files = []
        current_file = None
        
        # Simple regex-based parser (can be enhanced)
        # diff --git a/path/to/file b/path/to/file
        file_header_pattern = re.compile(r"^diff --git a/(.*) b/(.*)")
        chunk_header_pattern = re.compile(r"^@@ -(\d+),?(\d*) \+(\d+),?(\d*) @@")

        lines = diff_text.split('\n')
        
        for line in lines:
            if line.startswith("diff --git"):
                if current_file:
                    files.append(current_file)
                
                match = file_header_pattern.match(line)
                if match:
                    filename = match.group(2) # Use the 'b' path (new version)
                    current_file = {
                        "filename": filename,
                        "changes": [],
                        "raw_diff": line + "\n"
                    }
            elif current_file:
                current_file["raw_diff"] += line + "\n"
                # Here we could add more granular line parsing if needed by agents
                # For now, we pass the raw diff chunk per file to the LLM
        
        if current_file:
            files.append(current_file)
            
        return files
