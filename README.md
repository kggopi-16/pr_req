# Automated GitHub Pull Request Review Agent

A backend service that automatically reviews GitHub pull requests using a multi-agent AI system (LangChain + OpenAI).

## Setup

1.  **Environment Variables**:
    Rename `.env.example` to `.env` and fill in your keys:
    ```bash
    OPENAI_API_KEY=sk-...
    GITHUB_TOKEN=ghp_...
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Running the Application

You can run the server using `uvicorn` (recommended) or Python module mode.

### Option 1: Using Uvicorn (Recommended)
Run this from the project root:
```bash
uvicorn src.main:app --reload
```

### Option 2: Using Python
Run this from the project root:
```bash
python -m src.main
```

### Option 3: Streamlit UI
Run the interactive web interface:
```bash
streamlit run src/ui.py
```

## Usage

Once the server is running at `http://localhost:8000`, you can trigger a review.

### API Endpoint: `POST /review-pr`

**Request:**
```json
{
  "pr_url": "https://github.com/owner/repo/pull/1",
  "github_token": "optional_token_if_private"
}
```

**Example using cURL:**
```bash
curl -X POST "http://localhost:8000/review-pr" \
     -H "Content-Type: application/json" \
     -d '{"pr_url": "https://github.com/octocat/Hello-World/pull/12"}'
```

**Response:**
```json
{
  "summary": "Found 2 issues...",
  "issues": [
    {
      "file": "main.py",
      "line": 10,
      "severity": "medium",
      "category": "style",
      "comment": "Unused variable 'x'",
      "suggested_fix": "Remove the variable"
    }
  ]
}
```
