# Automated GitHub Pull Request Review Agent - Technical Documentation

## 1. System Overview
The **Automated GitHub Pull Request Review Agent** is a backend service designed to autonomously review code changes in GitHub Pull Requests. It utilizes a multi-agent AI architecture to analyze code for:
- **Static Analysis**: Unused variables, error handling, code smells.
- **Performance**: Nested loops, N+1 queries, expensive operations.
- **Security**: Injection vulnerabilities, hardcoded secrets, unsafe dependencies.

## 2. Architecture
The system follows a layered architecture:

```mermaid
graph LR
    Client[Client / GitHub Webhook] --> API[FastAPI Endpoint]
    API --> Orchestrator
    Orchestrator --> Agent1[Static Analysis Agent]
    Orchestrator --> Agent2[Performance Agent]
    Orchestrator --> Agent3[Security Agent]
    Agent1 --> Result[Aggregated Review]
    Agent2 --> Result
    Agent3 --> Result
    Result --> Response[JSON Response]
```

### Core Components

#### 2.1 GitHub Client (`src/github_client.py`)
- **Responsibility**: Fetches raw diffs from GitHub API and parses them into structured file chunks.
- **Key Methods**:
    - `fetch_pr_diff(pr_url)`: Retrieves the raw diff text.
    - `parse_diff(diff_text)`: Splits the diff by file for granular analysis.

#### 2.2 Orchestrator (`src/orchestrator.py`)
- **Responsibility**: Manages the lifecycle of a review request.
- **Workflow**:
    1.  Receives a list of file diffs.
    2.  Iterates through each file.
    3.  Invokes all registered LangChain agents (Static, Performance, Security) in sequence (or parallel).
    4.  Aggregates all found issues into a single `ReviewResponse`.

#### 2.3 Agents (`src/agents.py`)
- **Technology**: LangChain + OpenAI GPT-4.
- **Structure**: Each agent is a specific prompt chain designed to focus on one aspect of code quality.
- **Mock Mode**: If `MOCK_MODE=true` is set, agents are replaced with dummy functions that return static data, allowing testing without API costs.

## 3. API Reference

### `POST /review-pr`
Triggers a review for a specific Pull Request.

**Request Body:**
```json
{
  "pr_url": "https://github.com/owner/repo/pull/42",
  "github_token": "optional_personal_access_token"
}
```

**Or with Manual Diff:**
```json
{
  "diff_text": "diff --git a/main.py b/main.py..."
}
```

**Response:**
```json
{
  "summary": "Found 3 issues across 1 file.",
  "issues": [
    {
      "file": "src/main.py",
      "line": 15,
      "severity": "high",
      "category": "security",
      "comment": "Potential SQL injection detected.",
      "suggested_fix": "Use parameterized queries."
    }
  ],
  "total_issues": 1
}
```

## 4. Configuration

The application is configured via environment variables (in `.env`):

| Variable | Description | Required | Default |
| :--- | :--- | :--- | :--- |
| `OPENAI_API_KEY` | API Key for OpenAI (GPT-4). | Yes (unless Mock Mode) | - |
| `GITHUB_TOKEN` | GitHub PAT for fetching diffs. | No (for public repos) | - |
| `MOCK_MODE` | Set to `true` to bypass AI calls. | No | `false` |

## 5. Development

### Prerequisites
- Python 3.10+
- Pip

### Installation
```bash
pip install -r requirements.txt
```

### Running Tests
Unit and integration tests are located in `tests/`.
```bash
pytest
```
