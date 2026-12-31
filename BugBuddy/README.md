# BugBuddy – AI Bug Report Assistant

BugBuddy is a small Streamlit prototype for open-source issue triage. It accepts a bug report, checks for missing details, suggests a priority and possible next steps, and finds similar issues in a local sample dataset.

## Important: demo vs real integrations

- **Mock mode (default):** fully local. It uses deterministic Python rules and fictional sample issues. It does not call Nebius or Tavily.
- **Real API mode:** attempts to call Nebius and Tavily only when the corresponding environment variables are configured. If an API is unavailable, BugBuddy falls back to local demo results.
- Do not describe mock outputs as real AI-generated or live web-search results.

## Run locally

1. Install Python 3.10 or later.
2. Open this folder in VS Code.
3. Create and activate a virtual environment:

   Windows PowerShell:
   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   macOS/Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Install packages:
   ```bash
   pip install -r requirements.txt
   ```

5. Start the app:
   ```bash
   streamlit run app.py
   ```

## Optional API configuration

Set environment variables in your terminal. Never paste API keys into source code or commit them.

PowerShell:
```powershell
$env:NEBIUS_API_KEY="your_key"
$env:TAVILY_API_KEY="your_key"
$env:NEBIUS_MODEL="meta-llama/Llama-3.3-70B-Instruct"
streamlit run app.py
```

macOS/Linux:
```bash
export NEBIUS_API_KEY="your_key"
export TAVILY_API_KEY="your_key"
export NEBIUS_MODEL="meta-llama/Llama-3.3-70B-Instruct"
streamlit run app.py
```

Real API calls can consume paid quota if your account has billing enabled. Only enable them after confirming free credits or free allowance in your provider dashboard. Mock mode is the safe default.

## Current prototype limitations

- Similar-issue matching runs against the bundled fictional sample dataset, not GitHub.
- Mock analysis is rule-based, not an LLM.
- Tavily search and Nebius inference are optional integrations and require valid credentials and provider access.
- The prototype does not automatically create GitHub issues or modify repositories.

## Suggested next improvements

- Add a real GitHub repository/issue connector.
- Store submitted reports in a database.
- Add unit tests and more robust similarity matching.
- Add source attribution and validation for external search results.
