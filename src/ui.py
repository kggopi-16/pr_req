import streamlit as st
import asyncio
import sys
import os

# Add project root to sys.path so we can import from src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from dotenv import load_dotenv

# Load env vars
load_dotenv()

from src.github_client import GitHubClient
from src.orchestrator import Orchestrator
from src.models import PRRequest

# Page Config
st.set_page_config(
    page_title="GitHub PR Review Agent",
    page_icon="🤖",
    layout="wide"
)

# Title
st.title("🤖 Automated GitHub PR Review Agent")
st.markdown("Powered by **LangChain** & **OpenAI**")

# Sidebar for Configuration
with st.sidebar:
    st.header("Configuration")
    
    # API Keys (override .env if provided)
    openai_key = st.text_input("OpenAI API Key", type="password", help="Leave empty to use .env value")
    if openai_key:
        os.environ["OPENAI_API_KEY"] = openai_key
        
    github_token = st.text_input("GitHub Token", type="password", help="Leave empty to use .env value")
    
    st.divider()
    
    mock_mode = st.checkbox("Mock Mode", value=os.getenv("MOCK_MODE", "false").lower() == "true")
    if mock_mode:
        os.environ["MOCK_MODE"] = "true"
    else:
        os.environ["MOCK_MODE"] = "false"

# Main Input Area
col1, col2 = st.columns(2)

with col1:
    pr_url = st.text_input("GitHub PR URL", placeholder="https://github.com/owner/repo/pull/1")

with col2:
    manual_diff = st.text_area("Or Paste Manual Diff", height=150, placeholder="diff --git a/file.py b/file.py...")

# Action Button
if st.button("🚀 Review PR", type="primary"):
    if not pr_url and not manual_diff:
        st.error("Please provide either a PR URL or a Manual Diff.")
    else:
        with st.spinner("Analyzing Code Changes..."):
            try:
                # Initialize Components
                # Note: We re-init here to pick up any env var changes
                client = GitHubClient(token=github_token or None)
                orchestrator = Orchestrator()
                
                # 1. Get Diff
                diff_text = manual_diff
                if not diff_text and pr_url:
                    diff_text = client.fetch_pr_diff(pr_url)
                
                # 2. Parse
                files = client.parse_diff(diff_text)
                st.info(f"Found {len(files)} file(s) with changes.")
                
                # 3. Analyze (Async wrapper)
                async def run_analysis():
                    return await orchestrator.review_diff(files)
                
                review = asyncio.run(run_analysis())
                
                # Display Results
                st.success("Analysis Complete!")
                
                # Summary Metrics
                m1, m2, m3 = st.columns(3)
                m1.metric("Total Issues", review.total_issues)
                
                high_severity = len([i for i in review.issues if i.severity == 'high'])
                m2.metric("High Severity", high_severity)
                
                files_affected = len(set(i.file for i in review.issues))
                m3.metric("Files Affected", files_affected)
                
                st.divider()
                
                # Detailed Issues
                st.subheader("📝 Detailed Review")
                
                if not review.issues:
                    st.balloons()
                    st.success("No issues found! LGTM 👍")
                else:
                    for issue in review.issues:
                        severity_color = {
                            "low": "blue",
                            "medium": "orange",
                            "high": "red",
                            "critical": "red"
                        }.get(issue.severity, "grey")
                        
                        with st.expander(f"[{issue.severity.upper()}] {issue.file}:{issue.line} - {issue.category}"):
                            st.markdown(f"**Severity:** :{severity_color}[{issue.severity.upper()}]")
                            st.markdown(f"**Category:** {issue.category}")
                            st.markdown(f"**Comment:** {issue.comment}")
                            if issue.suggested_fix:
                                st.code(issue.suggested_fix, language="python") # Defaulting to python highlighting
                                
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
                st.exception(e)

# Footer
st.markdown("---")
st.caption("Automated PR Review Agent | v0.1.0")
